"""Browser regressions for shared Grand Grammar progress."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from threading import Thread
import unittest

from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parents[1]
ACTIVE = "/workspace/grammar/UNIFIED-GRAMMAR-2.4.10.html"
ARCHIVE = "/01_RELEASES/GRAND-GRAMMAR-2.4.10/UNIFIED-GRAMMAR-2.4.10.html"
LEGACY_KEY = "lingua.grandgrammar.unified.2410.v1"


def legacy_profile():
    return {
        "schema": 1, "product": "grand-grammar-unified-2410", "profiles": {},
        "exam": {"variant": 0, "answers": {"01:1": "opens"}, "submitted": False, "date": None},
    }


class CourseHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class GrandGrammarProgress(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        handler = partial(CourseHandler, directory=ROOT)
        server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        cls.addClassCleanup(server.server_close)
        cls.addClassCleanup(thread.join)
        cls.addClassCleanup(server.shutdown)
        cls.origin = f"http://127.0.0.1:{server.server_port}"
        cls.driver = sync_playwright().start()
        cls.addClassCleanup(cls.driver.stop)
        cls.browser = cls.driver.chromium.launch()
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.context = self.browser.new_context()
        self.addCleanup(self.context.close)
        allowed = {self.origin + path for path in (ACTIVE, ARCHIVE)}
        self.context.route("**/*", lambda route:
                           route.continue_() if route.request.url in allowed else route.abort())

    def open(self, path=ACTIVE):
        page = self.context.new_page()
        page.goto(self.origin + path)
        return page

    @staticmethod
    def tab(page, name):
        page.locator(f'[data-page="{name}"]').click()

    @staticmethod
    def answer(page, key):
        return page.locator(f'[data-answer="{key}"]')

    def save_answer(self, page, key, answer):
        self.answer(page, key).fill(answer)
        expect(page.locator("#storageStatus")).not_to_contain_text("Сохраняем прогресс")

    def export(self, page):
        with page.expect_download() as capture:
            page.locator("#quickBackup").click()
        return json.loads(capture.value.path().read_text(encoding="utf-8"))

    def practice(self, page):
        self.tab(page, "Академии")
        page.locator('[data-open="01"]').click()
        frame = page.frame_locator("#moduleFrame")
        frame.locator("#nav button").get_by_text("Практика", exact=True).click()
        return frame

    def test_two_tabs_keep_distinct_exam_answers(self):
        first, second = self.open(), self.open()
        for page in (first, second):
            self.tab(page, "Общий экзамен")

        self.save_answer(first, "01:1", "opens")
        self.save_answer(second, "01:2", "is")
        second.reload()
        self.tab(second, "Общий экзамен")

        expect(self.answer(second, "01:1")).to_have_value("opens", timeout=2000)
        expect(self.answer(second, "01:2")).to_have_value("is")
        expect(second.locator("#answered")).to_contain_text("2/250")

    def test_same_exam_answer_conflict_preserves_saved_answer(self):
        first, second = self.open(), self.open()
        for page in (first, second):
            self.tab(page, "Общий экзамен")

        self.save_answer(first, "01:1", "opens")
        self.save_answer(second, "01:1", "open")

        expect(second.locator("#notice")).to_contain_text("другой вкладке", timeout=2000)
        expect(self.answer(second, "01:1")).to_have_value("open")
        with second.expect_download() as copy:
            second.get_by_role("button", name="Скачать несохранённый ответ").click()
        self.assertEqual(copy.value.path().read_text(encoding="utf-8"), "open")
        self.assertEqual(self.export(first)["exam"]["answers"]["01:1"], "opens")

    def test_embedded_module_save_preserves_other_tabs_exam_answers(self):
        exam, course = self.open(), self.open()
        self.tab(exam, "Общий экзамен")
        frame = self.practice(course)

        self.save_answer(exam, "01:1", "opens")
        frame.locator("#response").fill("incorrect")
        frame.locator("#checkAnswer").click()

        result = self.export(course)
        self.assertEqual(result["exam"]["answers"].get("01:1"), "opens")
        self.assertFalse(result["profiles"]["01"]["records"]["u01-01"]["first"])

    def test_stale_module_save_keeps_other_tabs_attempt_and_exports_conflicting_copy(self):
        first, second = self.open(), self.open()
        current, stale = self.practice(first), self.practice(second)
        canonical = json.loads(stale.locator("#course").text_content())[0]["questions"][0]["a"]

        current.locator("#response").fill("incorrect")
        current.locator("#checkAnswer").click()
        self.assertFalse(self.export(first)["profiles"]["01"]["records"]["u01-01"]["first"])
        stale.locator("#response").fill(canonical)
        stale.locator("#checkAnswer").click()

        expect(second.locator("#notice")).to_contain_text("другой вкладке")
        with second.expect_download() as copy:
            second.get_by_role("button", name="Скачать несохранённый профиль модуля").click()
        self.assertTrue(json.loads(copy.value.path().read_text(encoding="utf-8"))["records"]["u01-01"]["first"])
        self.assertFalse(self.export(second)["profiles"]["01"]["records"]["u01-01"]["first"])

    def test_old_tab_cannot_write_into_a_new_attempt_with_the_same_variant(self):
        active, stale = self.open(), self.open()
        for page in (active, stale):
            self.tab(page, "Общий экзамен")
        active.on("dialog", lambda dialog: dialog.accept())
        for variant in (2, 3, 1):
            active.locator("#newExam").click()
            expect(active.locator("#stage")).to_contain_text(f"Вариант {variant} из 3")

        self.save_answer(stale, "01:1", "stale answer")

        expect(stale.locator("#notice")).to_contain_text("другой вкладке")
        self.assertEqual(self.export(active)["exam"]["answers"], {})

    def test_legacy_profile_migrates_without_archived_writes(self):
        active = self.open()
        active.evaluate("([key, value]) => localStorage.setItem(key, value)",
                        [LEGACY_KEY, json.dumps(legacy_profile())])
        active.reload()
        self.tab(active, "Общий экзамен")
        expect(self.answer(active, "01:1")).to_have_value("opens")
        self.save_answer(active, "01:2", "is")

        archive = self.open(ARCHIVE)
        self.tab(archive, "Общий экзамен")
        expect(self.answer(archive, "01:2")).to_have_value("", timeout=2000)
        self.answer(archive, "01:1").fill("open")

        active.reload()
        self.tab(active, "Общий экзамен")
        expect(self.answer(active, "01:1")).to_have_value("opens")
        expect(self.answer(active, "01:2")).to_have_value("is")

    def test_malformed_legacy_profile_stays_available_for_explicit_recovery(self):
        page = self.open()
        malformed = '{"schema":1,"product":"grand-grammar-unified-2410","profiles":'
        page.evaluate("([key, value]) => localStorage.setItem(key, value)", [LEGACY_KEY, malformed])
        page.reload()
        self.tab(page, "Общий экзамен")
        self.answer(page, "01:1").fill("unsaved")
        self.tab(page, "Резервная копия")
        self.assertEqual(page.evaluate("(key) => localStorage.getItem(key)", LEGACY_KEY), malformed)
        expect(page.locator("#storageStatus")).to_contain_text("не читается")

        invalid = legacy_profile()
        invalid["exam"]["answers"]["01:1"] = None
        page.locator("#importAll").set_input_files({
            "name": "invalid.json", "mimeType": "application/json",
            "buffer": json.dumps(invalid).encode("utf-8"),
        })
        expect(page.locator("#notice")).to_contain_text("Импорт отклонён")
        self.assertEqual(page.evaluate("(key) => localStorage.getItem(key)", LEGACY_KEY), malformed)
        page.once("dialog", lambda dialog: dialog.accept())
        page.locator("#importAll").set_input_files({
            "name": "recovery.json", "mimeType": "application/json",
            "buffer": json.dumps(legacy_profile()).encode("utf-8"),
        })
        expect(page.locator("#notice")).to_contain_text("Полный профиль восстановлен")
        page.reload()
        self.tab(page, "Общий экзамен")
        expect(self.answer(page, "01:1")).to_have_value("opens")
        self.assertEqual(page.evaluate("(key) => localStorage.getItem(key)", LEGACY_KEY), malformed)

    def test_malformed_active_profile_can_be_downloaded_without_overwriting_it(self):
        page = self.open()
        self.tab(page, "Общий экзамен")
        self.save_answer(page, "01:1", "opens")
        damaged = '{"exam":'
        key = page.evaluate("() => localStorage.key(0)")
        page.evaluate("([key, value]) => localStorage.setItem(key, value)", [key, damaged])
        page.reload()
        self.tab(page, "Общий экзамен")
        self.answer(page, "01:1").fill("a new answer")

        with page.expect_download() as copy:
            page.locator("#quickBackup").click()
        self.assertEqual(copy.value.path().read_text(encoding="utf-8"), damaged)
        self.assertEqual(page.evaluate("(key) => localStorage.getItem(key)", key), damaged)


if __name__ == "__main__":
    unittest.main()
