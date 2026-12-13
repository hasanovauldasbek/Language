"""Browser regressions for the editable Uzbek 6 course.

Run with python -m unittest discover -s tests -p test_uzbek_progress.py.
"""

import json
from copy import deepcopy
from pathlib import Path
import unittest

from playwright.sync_api import expect, sync_playwright


ROOT = Path(__file__).resolve().parents[1]
ORIGIN = "http://127.0.0.1:46286"
COURSE = "/workspace/uzbek/Lingua-Studio-6-Uzbek.html"
HISTORICAL_COURSE = "/01_RELEASES/LINGUA-06-UZ/release/Lingua-Studio-6-Uzbek.html"
LEGACY_KEY = "lingua-6-uzbek-v1"


def legacy_backup():
    blank = {
        "completed": {}, "errors": {}, "typing": [], "hands": [], "drafts": {},
        "diagnostic": None, "imports": [], "letter": {}, "pos": [1, 1, 0],
    }
    lot = {
        "completed": {"1-1-0": 1760000000000},
        "errors": {"hujjat": {
            "expected": "hujjat", "wrong": "hujat", "kind": "Орфография",
            "attempts": 1, "stage": 0, "due": 1760000000000,
        }},
        "typing": [{
            "date": 1760000000000, "l": 1, "u": 1, "acc": 97, "cpm": 88, "sec": 35.4,
        }],
        "hands": [{
            "date": 1760000000000, "hand": "left", "minutes": 7.5, "score": 3,
            "l": 1, "u": 1,
        }],
        "drafts": {"1-1-0": "Avvalgi qoralama", "doc-15-1": "Hujjat"},
        "diagnostic": {
            "spell": 25, "grammar": 9, "recommended": 2, "date": 1760000000000,
        },
        "imports": [{"lot": "huquq", "cyr": "ҳуқуқ"}],
        "letter": {"q": 3},
        "pos": [1, 1, 0],
    }
    cyr = deepcopy(blank)
    cyr["drafts"]["1-1-0"] = "Кириллдаги қоралама"
    return {"schema": 1, "script": "lot", "lot": lot, "cyr": cyr}


class UzbekProgress(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.playwright = sync_playwright().start()
        cls.addClassCleanup(cls.playwright.stop)
        cls.browser = cls.playwright.chromium.launch()
        cls.addClassCleanup(cls.browser.close)

    def setUp(self):
        self.context = self.browser.new_context()
        self.addCleanup(self.context.close)

        def serve_course(route):
            path = {
                ORIGIN + COURSE: ROOT / COURSE[1:],
                ORIGIN + HISTORICAL_COURSE: ROOT / HISTORICAL_COURSE[1:],
            }.get(route.request.url)
            if path:
                route.fulfill(path=path, content_type="text/html; charset=utf-8")
            else:
                route.abort()

        self.context.route("**/*", serve_course)
        self.page = self.open_course()

    def open_course(self, path=COURSE):
        page = self.context.new_page()
        page.goto(ORIGIN + path)
        return page

    @staticmethod
    def tab(page, name):
        page.locator(f'[data-tab="{name}"]').click()

    @staticmethod
    def finish_lesson(page):
        page.locator("#selfcheck").check()
        page.locator("#complete").click()
        expect(page.locator("#complete")).to_have_text("Отмечено — повторить")

    def export(self, page):
        self.tab(page, "backup")
        with page.expect_download() as result:
            page.locator("#export").click()
        return json.loads(result.value.path().read_text(encoding="utf-8"))

    def import_backup(self, page, backup):
        self.tab(page, "backup")
        page.once("dialog", lambda dialog: dialog.accept())
        page.locator("#import").set_input_files({
            "name": "profile.json", "mimeType": "application/json",
            "buffer": json.dumps(backup, ensure_ascii=False).encode("utf-8"),
        })

    def test_stale_navigation_does_not_erase_progress(self):
        stale = self.open_course()
        self.page.locator("#resume").click()
        self.page.locator("#draft").fill("Bugungi mashq")
        self.finish_lesson(self.page)

        backup = self.export(stale)
        self.assertEqual(backup["lot"]["drafts"].get("1-1-0"), "Bugungi mashq")
        self.assertIn("1-1-0", backup["lot"]["completed"])

    def test_two_tabs_keep_changes_to_distinct_lessons(self):
        other = self.open_course()
        self.page.locator("#resume").click()
        other.locator("#resume").click()
        other.locator('[data-mode="1"]').click()

        self.page.locator("#draft").fill("Birinchi matn")
        self.finish_lesson(self.page)
        other.locator("#draft").fill("Keyingi matn")
        self.finish_lesson(other)

        backup = self.export(self.open_course())
        self.assertEqual(backup["lot"]["drafts"], {
            "1-1-0": "Birinchi matn", "1-1-1": "Keyingi matn",
        })
        self.assertEqual(set(backup["lot"]["completed"]), {"1-1-0", "1-1-1"})

    def test_edit_conflict_preserves_saved_and_unsaved_drafts(self):
        other = self.open_course()
        self.page.locator("#resume").click()
        other.locator("#resume").click()

        self.page.locator("#draft").fill("Saqlangan matn")
        self.finish_lesson(self.page)
        other.locator("#draft").fill("Ikkinchi matn")

        expect(other.locator("#storage")).to_contain_text("в другой вкладке", timeout=1800)
        expect(other.locator("#draft")).to_have_value("Ikkinchi matn")
        self.assertEqual(self.export(self.open_course())["lot"]["drafts"]["1-1-0"], "Saqlangan matn")

    def test_invalid_import_preserves_both_profiles(self):
        self.page.locator("#resume").click()
        self.page.locator("#draft").fill("Saqlangan matn")
        self.finish_lesson(self.page)

        corrupted = legacy_backup()
        corrupted["cyr"]["typing"] = [None]
        self.import_backup(self.page, corrupted)

        expect(self.page.locator("#bf2")).to_be_visible(timeout=1800)
        self.page.reload()
        self.page.locator("#resume").click()
        expect(self.page.locator("#draft")).to_have_value("Saqlangan matn")
        expect(self.page.locator("#complete")).to_have_text("Отмечено — повторить")
        self.page.locator("#script").select_option("cyr")
        expect(self.page.locator("#draft")).to_have_value("")

    def test_previously_damaged_backup_still_allows_recovery(self):
        broken = legacy_backup()
        broken["lot"]["typing"] = [None]
        raw = json.dumps(broken)
        self.page.evaluate("([k, v]) => localStorage.setItem(k, v)", [LEGACY_KEY, raw])
        self.page.reload()

        expect(self.page.locator("#storage")).to_contain_text("повреждены")
        self.tab(self.page, "backup")
        self.assertEqual(self.page.evaluate("(k) => localStorage.getItem(k)", LEGACY_KEY), raw)
        self.import_backup(self.page, legacy_backup())
        expect(self.page.locator("#bf2")).to_have_text("Резервная копия восстановлена.")
        self.page.reload()
        self.page.locator("#resume").click()
        expect(self.page.locator("#draft")).to_have_value("Avvalgi qoralama")

    def test_legacy_backup_round_trip_preserves_both_scripts(self):
        original = legacy_backup()
        self.import_backup(self.page, original)
        expect(self.page.locator("#bf2")).to_be_visible(timeout=1800)

        exported = self.export(self.page)
        for script in ("lot", "cyr"):
            for field, value in original[script].items():
                self.assertEqual(exported[script][field], value, f"{script}.{field}")
        with self.browser.new_context() as target:
            target.route(ORIGIN + COURSE, lambda route: route.fulfill(
                path=ROOT / COURSE[1:], content_type="text/html; charset=utf-8",
            ))
            page = target.new_page()
            page.goto(ORIGIN + COURSE)
            self.import_backup(page, exported)
            expect(page.locator("#bf2")).to_be_visible(timeout=1800)
            page.reload()
            page.locator("#resume").click()
            expect(page.locator("#draft")).to_have_value("Avvalgi qoralama")
            page.locator("#script").select_option("cyr")
            expect(page.locator("#draft")).to_have_value("Кириллдаги қоралама")

    def test_legacy_storage_migrates_without_historical_overwrite(self):
        original = legacy_backup()
        self.page.evaluate("([k, v]) => localStorage.setItem(k, v)", [LEGACY_KEY, json.dumps(original)])
        self.page.reload()
        self.page.locator("#resume").click()
        expect(self.page.locator("#draft")).to_have_value("Avvalgi qoralama")
        self.page.locator("#draft").fill("Yangi qoralama")
        self.finish_lesson(self.page)

        archive = self.open_course(HISTORICAL_COURSE)
        archive.locator("#resume").click()
        expect(archive.locator("#draft")).to_have_value("Avvalgi qoralama", timeout=1800)
        archive.locator("#draft").fill("Arxivdagi qoralama")
        self.finish_lesson(archive)

        self.page.reload()
        self.page.locator("#resume").click()
        expect(self.page.locator("#draft")).to_have_value("Yangi qoralama")

    def test_diagnostic_resumes_an_answered_question_and_next_question(self):
        self.tab(self.page, "diag")
        self.page.locator("#diagstart").click()
        self.page.locator("[data-opt]").first.click()
        expect(self.page.locator("#df")).to_be_visible()
        feedback = self.page.locator("#df").inner_text()

        self.tab(self.page, "home")
        self.tab(self.page, "diag")
        expect(self.page.locator("#df")).to_have_text(feedback, timeout=1800)
        self.page.locator("#dn").click()

        self.page.reload()
        self.tab(self.page, "diag")
        expect(self.page.locator("#view .muted").first).to_contain_text("Вопрос 2 из 40")
        self.page.locator("#script").select_option("cyr")
        expect(self.page.locator("#diagstart")).to_be_visible()
        self.page.locator("#script").select_option("lot")
        expect(self.page.locator("#view .muted").first).to_contain_text("Вопрос 2 из 40")
        self.page.once("dialog", lambda dialog: dialog.accept())
        self.page.locator("#diagrestart").click()
        expect(self.page.locator("#view .muted").first).to_contain_text("Вопрос 1 из 40")


if __name__ == "__main__":
    unittest.main()
