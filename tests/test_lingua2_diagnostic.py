"""Browser regression for the active LINGUA 2 entry point.

Run with python -m unittest discover -s tests -p test_lingua2_diagnostic.py -v.
LINGUA2_TEST_ARCHIVE=1 runs the same checks against the historical HTML.
"""

import json
import os
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
RELEASE = "02_LINGUA_2/release"
ARCHIVE = f"/{RELEASE}/Lingua-Studio-2.html"
ACTIVE = "/workspace/lingua2/index.html"
BANK = json.loads((ROOT / RELEASE / "diagnostic.json").read_text(encoding="utf-8"))


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_args):
        pass


class Lingua2DiagnosticTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(
            ("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT))
        )
        cls.addClassCleanup(cls.server.server_close)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.addClassCleanup(cls.server.shutdown)
        cls.origin = f"http://127.0.0.1:{cls.server.server_port}"
        cls.path = ARCHIVE if os.environ.get("LINGUA2_TEST_ARCHIVE") else ACTIVE
        playwright = sync_playwright().start()
        cls.addClassCleanup(playwright.stop)
        launch = {}
        if executable := os.environ.get("LINGUA2_CHROMIUM"):
            launch["executable_path"] = executable
        cls.browser = playwright.chromium.launch(**launch)
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.page = self.browser.new_page()
        self.page.set_default_timeout(4000)
        self.addCleanup(self.page.close)
        self.errors = []
        self.page.on("pageerror", lambda error: self.errors.append(str(error)))
        self.page.add_init_script("Math.random = () => 0")

    def tearDown(self):
        self.assertEqual(self.errors, [])

    def open(self, path=None):
        response = self.page.goto(self.origin + (path or self.path))
        self.assertTrue(response.ok)

    def start(self, language="ru"):
        self.page.locator("#lang").select_option(language)
        self.page.locator('#nav [data-go="diagnosis"]').click()
        self.page.locator("#beginDiag").click()

    def answer(self, question, correct=True):
        index = question["a"]
        if not correct:
            index = (index + 1) % len(question["options"])
        self.page.get_by_role(
            "button", name=question["options"][index], exact=True
        ).click()

    def complete_choices(self, language, *, language_correct, workplace_correct):
        for index, question in enumerate(BANK[language]):
            self.answer(question, language_correct if index < 4 else workplace_correct)

    def type_sample(self, *, correct=True):
        text = self.page.locator("#app .target").inner_text()
        self.page.locator("#dType").fill(text if correct else "x" * len(text))
        self.page.locator("#dFinish").click()

    def skip_writing(self):
        skip = self.page.locator("#dSkipWrite")
        if skip.count():
            skip.click()
        else:
            self.page.locator("#dDone").click()

    def recommendation(self):
        return self.page.locator("#app h1").last.inner_text()

    def test_choice_order_is_shuffled_and_attempt_resumes(self):
        self.open()
        self.start("en")
        question = BANK["en"][0]
        first_order = self.page.locator("[data-assess]").all_inner_texts()
        self.assertCountEqual(first_order, question["options"])
        self.assertNotEqual(first_order, question["options"])
        self.answer(question)
        self.page.locator("#skipDiag").click()
        next_order = self.page.locator("[data-assess]").all_inner_texts()
        self.page.reload()
        self.assertEqual(
            self.page.locator("[data-assess]").all_inner_texts(), next_order
        )
        for question in BANK["en"][2:]:
            self.answer(question)
        self.page.locator("#dSkip").click()
        self.skip_writing()
        self.assertIn("13 из 14", self.page.locator("#app").inner_text())
        self.assertIn("Пропущено", self.page.locator("#app details").nth(1).text_content())
        self.page.evaluate("Math.random = () => 0.999999")
        self.page.locator('#nav [data-go="diagnosis"]').click()
        self.page.locator("#beginDiag").click()
        self.assertNotEqual(
            self.page.locator("[data-assess]").all_inner_texts(), first_order
        )

    def test_workplace_answers_cannot_replace_language_floor(self):
        self.open()
        self.start()
        self.complete_choices("ru", language_correct=False, workplace_correct=True)
        self.type_sample()
        self.page.locator("#dWrite").fill("Отдел получил заявку. Срок проверки уточняется.")
        self.page.locator("#dDone").click()
        self.assertEqual(self.recommendation(), "Старт с уровня 1")
        self.assertIn("0 / 4", self.page.locator("#language-result").inner_text())
        self.assertIn("10 / 10", self.page.locator("#workplace-result").inner_text())

    def test_placement_requires_both_samples_and_accurate_copying(self):
        cases = [
            ("skip", "en", True, False, False, 1),
            ("skip writing", "uz", True, True, False, 1),
            ("inaccurate", "uzc", False, True, True, 1),
            ("complete", "en", True, True, True, 11),
        ]
        self.open()
        for name, language, accurate, typing, writing, level in cases:
            with self.subTest(name):
                self.start(language)
                self.complete_choices(
                    language, language_correct=True, workplace_correct=False
                )
                if typing:
                    self.type_sample(correct=accurate)
                else:
                    self.page.locator("#dSkip").click()
                if writing:
                    self.page.locator("#dWrite").fill("A brief independent sample.")
                    self.page.locator("#dDone").click()
                else:
                    self.skip_writing()
                self.assertEqual(self.recommendation(), f"Старт с уровня {level}")
                self.page.locator("#acceptPlacement").click()
                self.assertIn(
                    f"Уровень {level}", self.page.locator("#app h1").last.inner_text()
                )

    def test_migration_preserves_learning_progress_in_a_separate_profile(self):
        self.open(ARCHIVE)
        archived = self.page.evaluate(
            """() => {
                const old = {
                    ...fresh(), lang: 'en', theme: 'dark', russian5: { untouched: true },
                    academy2: {
                        en: {
                            level: 12, done: [11], works: {
                                11: { original: 'First draft.', text: 'Edited draft.' }
                            },
                            session: null,
                            diag: {
                                answers: BANK.en.map(q => q.a),
                                recommend: 21, typing: { skipped: true }, text: '',
                                date: '2026-12-11T09:00:00.000Z'
                            }
                        }
                    }
                };
                const value = JSON.stringify(old);
                localStorage.setItem('lingua.studio.v1', value);
                return value;
            }"""
        )
        self.open()
        self.assertEqual(self.page.locator("#lang").input_value(), "en")
        self.page.locator('#nav [data-go="profile"]').click()
        self.assertEqual(self.recommendation(), "Старт с уровня 1")
        self.page.locator("#acceptPlacement").click()
        self.assertIn("Уровень 12", self.page.locator("#app h1").last.inner_text())
        self.page.locator("#lang").select_option("uz")
        self.page.reload()
        self.assertEqual(self.page.locator("#lang").input_value(), "uz")
        self.assertEqual(
            self.page.evaluate("localStorage.getItem('lingua.studio.v1')"), archived
        )
        saved = self.page.evaluate("JSON.parse(localStorage.getItem(KEY))")
        self.assertEqual(
            saved["academy2"]["en"]["works"]["11"]["text"], "Edited draft."
        )
        self.assertNotIn("russian5", saved)


if __name__ == "__main__":
    unittest.main()
