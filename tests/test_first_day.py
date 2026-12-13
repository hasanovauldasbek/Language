import json
import os
import tempfile
import threading
import unittest
from datetime import datetime, timedelta, timezone
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


SITE = Path(__file__).resolve().parents[1]
LESSON_URL = "/workspace/english-foundation/index.html"
COMPLETION = datetime(2026, 12, 13, 11, 15, tzinfo=timezone.utc)
ASSESSMENT_CRITERIA = ["Выполнение задачи", "Понятность", "Форма глагола", "Самостоятельность"]


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


class FirstDayTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=SITE))
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.addClassCleanup(cls.server.server_close)
        cls.addClassCleanup(cls.thread.join)
        cls.addClassCleanup(cls.server.shutdown)

        # Chromium may write diagnostics beside its process on Windows.
        scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(scratch.cleanup)
        cls.addClassCleanup(os.chdir, Path.cwd())
        os.chdir(scratch.name)
        cls.playwright = sync_playwright().start()
        cls.addClassCleanup(cls.playwright.stop)
        cls.browser = cls.playwright.chromium.launch()
        cls.addClassCleanup(cls.browser.close)
        cls.url = f"http://127.0.0.1:{cls.server.server_port}{LESSON_URL}"

    def setUp(self):
        self.context = self.browser.new_context(viewport={"width": 390, "height": 720}, timezone_id="UTC")
        self.addCleanup(self.context.close)
        self.page = self.context.new_page()
        self.page.set_default_timeout(4000)
        self.page.clock.set_fixed_time(COMPLETION)

    def open_lesson(self):
        response = self.page.goto(self.url)
        self.assertEqual(response.status, 200)
        expect(self.page.get_by_role("heading", level=1, name="My first day")).to_be_visible()

    def reach_listening(self):
        self.page.get_by_role("button", name="Пропустить пробу").click()
        self.page.get_by_role("radio", name="at home", exact=True).check()
        self.page.get_by_role("radio", name="studies", exact=True).check()
        self.page.get_by_role("button", name="Проверить ответы").click()
        expect(self.page.get_by_role("status").filter(has_text="Sam работает в офисе")).to_be_visible()
        self.page.get_by_role("radio", name="in an office", exact=True).check()
        self.page.get_by_role("radio", name="study", exact=True).check()
        self.page.get_by_role("button", name="Проверить ответы").click()
        self.page.get_by_role("button", name="К аудированию").click()
        expect(self.page.get_by_role("heading", name="Поймите короткий разговор")).to_be_focused()

    def reach_writing(self):
        self.reach_listening()
        self.page.get_by_text("Прочитать расшифровку", exact=True).click()
        self.page.get_by_role("radio", name="at home", exact=True).check()
        self.page.get_by_role("radio", name="at nine", exact=True).check()
        self.page.get_by_role("button", name="Проверить ответы").click()
        self.page.get_by_role("button", name="К письменной практике").click()

    def prepare_final_probe(self):
        self.reach_writing()
        self.page.get_by_role("textbox", name="Ваше сообщение").fill(
            "Hi, I’m Mira. I study English at home. See you at nine."
        )
        self.page.get_by_role("checkbox", name="Я сверил сообщение с критериями").check()
        self.page.get_by_role("button", name="К итоговой пробе").click()

    def rate(self):
        for criterion in ASSESSMENT_CRITERIA:
            self.page.get_by_role("combobox", name=criterion).select_option("2")

    def test_lesson_resume_materials_and_exact_weekly_review(self):
        self.page.clock.set_fixed_time(COMPLETION - timedelta(days=2))
        self.open_lesson()
        expect(self.page.get_by_role("button", name="Пропустить пробу")).to_be_in_viewport(ratio=1)
        self.assertEqual(self.page.get_by_text("Samira", exact=False).count(), 0)
        self.prepare_final_probe()
        self.page.get_by_role("textbox", name="Ваш ответ").fill(
            "Hi Rosa, I’m Mira. I study English at home. See you at eleven."
        )
        self.page.reload()
        expect(self.page.get_by_role("heading", name="Итоговая проба")).to_be_visible()
        expect(self.page.get_by_role("textbox", name="Ваш ответ")).to_have_value(
            "Hi Rosa, I’m Mira. I study English at home. See you at eleven."
        )
        self.page.clock.set_fixed_time(COMPLETION)
        self.rate()
        self.page.get_by_role("button", name="Завершить занятие").click()
        expect(self.page.get_by_text("Разговор выполнен с расшифровкой.", exact=True)).to_be_visible()
        self.page.get_by_role("link", name="Рабочий лист · страницы 1–10").scroll_into_view_if_needed()
        for label, fragment in (("Рабочий лист · страницы 1–10", "#page=1"), ("Ключ к печатной тетради · страница 1", "#page=1")):
            link = self.page.get_by_role("link", name=label)
            url = link.evaluate("link => link.href")
            self.assertTrue(url.endswith(fragment), url)
            response = self.context.request.get(url.split("#")[0])
            self.assertEqual(response.status, 200)
            self.assertTrue(response.body().startswith(b"%PDF-"))

        self.page.clock.set_fixed_time(COMPLETION + timedelta(days=7, milliseconds=-1))
        self.page.goto(self.url + "#review")
        expect(self.page.get_by_role("heading", name="Занятие завершено")).to_be_visible()
        self.assertEqual(self.page.get_by_text("Samira", exact=False).count(), 0)
        self.assertEqual(self.page.get_by_role("textbox", name="Ваш ответ").count(), 0)

        self.page.clock.set_fixed_time(COMPLETION + timedelta(days=7))
        self.page.reload()
        self.page.get_by_role("button", name="Открыть задание через неделю").click()
        expect(self.page.get_by_text("Samira", exact=False)).to_be_visible()
        self.page.get_by_role("textbox", name="Ваш ответ").fill(
            "Hi Samira, my name is Mira. I work in an office. See you at eight."
        )
        self.rate()
        self.page.get_by_role("button", name="Сохранить отложенную пробу").click()
        self.page.reload()
        expect(self.page.get_by_text("Результат через неделю сохранён", exact=False)).to_be_visible()
        self.page.clock.set_fixed_time(COMPLETION + timedelta(days=7, milliseconds=-1))
        self.page.goto(self.url + "#review")
        self.assertEqual(self.page.get_by_text("Samira", exact=False).count(), 0)
        self.assertEqual(self.page.get_by_text("Результат через неделю сохранён", exact=False).count(), 0)

    def test_import_preserves_completion_date_and_rejects_an_invalid_copy(self):
        self.open_lesson()
        self.prepare_final_probe()
        self.page.get_by_role("textbox", name="Ваш ответ").fill("Hello, Rosa. I work in an office. See you at eleven.")
        self.rate()
        self.page.get_by_role("button", name="Завершить занятие").click()
        self.page.get_by_text("Резервная копия прогресса", exact=True).click()
        with self.page.expect_download() as event:
            self.page.get_by_role("button", name="Скачать копию").click()
        copy = event.value.path().read_bytes()

        restored = self.browser.new_context(timezone_id="UTC")
        self.addCleanup(restored.close)
        page = restored.new_page()
        page.clock.set_fixed_time(COMPLETION + timedelta(days=6))
        page.goto(self.url)
        page.get_by_text("Резервная копия прогресса", exact=True).click()
        import_file = page.get_by_label("Восстановить из файла")
        import_file.set_input_files({"name": "progress.json", "mimeType": "application/json", "buffer": copy})
        expect(page.get_by_text("Прогресс из копии добавлен.")).to_be_visible()
        expect(page.get_by_role("heading", name="Занятие завершено")).to_be_visible()
        expect(page.get_by_role("button", name="Открыть задание через неделю")).to_have_count(0)
        broken = json.loads(copy)
        broken["version"] = -1
        import_file.set_input_files({
            "name": "corrupt.json", "mimeType": "application/json", "buffer": json.dumps(broken).encode()
        })
        expect(page.get_by_text("Выберите копию урока My first day.")).to_be_visible()
        changed = json.loads(copy)
        for record in changed["records"]:
            if record["activity"] == "immediate" and record["type"] == "attempt":
                record["revision"] += 1
                record["at"] += 86_400_000
        import_file.set_input_files({
            "name": "changed.json", "mimeType": "application/json", "buffer": json.dumps(changed).encode()
        })
        expect(page.get_by_text("Выберите копию урока My first day.")).to_be_visible()
        page.clock.set_fixed_time(COMPLETION + timedelta(days=7))
        page.reload()
        expect(page.get_by_role("button", name="Открыть задание через неделю")).to_be_visible()

    def test_drafts_from_two_tabs_remain_available(self):
        self.open_lesson()
        other = self.context.new_page()
        other.goto(self.url)
        first_text = "Hi Nora, I’m Ayla. I study English. See you at ten."
        second_text = "Hello Nora, I’m Ben. I work in town. See you at ten."
        self.page.get_by_role("textbox", name="Ваш ответ").fill(first_text)
        self.page.clock.set_fixed_time(COMPLETION + timedelta(seconds=1))
        other.get_by_role("textbox", name="Ваш ответ").fill(second_text)
        self.page.reload()
        expect(self.page.get_by_role("textbox", name="Ваш ответ")).to_have_value(second_text)
        self.page.get_by_text("Другие сохранённые черновики", exact=True).click()
        expect(self.page.get_by_text(first_text, exact=True)).to_be_visible()
        self.page.get_by_role("button", name="Открыть черновик 1", exact=False).click()
        expect(self.page.get_by_role("textbox", name="Ваш ответ")).to_have_value(first_text)

    def test_storage_denial_remains_visible_and_allows_an_export(self):
        self.page.add_init_script("""
            Storage.prototype.setItem = () => { throw new DOMException('Blocked', 'SecurityError'); };
        """)
        self.open_lesson()
        expect(self.page.get_by_role("alert")).to_contain_text("Браузер не смог сохранить")
        self.page.get_by_role("textbox", name="Ваш ответ").fill("An unsaved draft")
        expect(self.page.get_by_text("Черновик пока открыт в этой вкладке.")).to_be_visible()
        self.page.get_by_text("Резервная копия прогресса", exact=True).click()
        with self.page.expect_download() as event:
            self.page.get_by_role("button", name="Скачать копию").click()
        self.assertIn("An unsaved draft", event.value.path().read_text(encoding="utf-8"))

    def test_one_letter_does_not_complete_a_written_probe(self):
        self.open_lesson()
        self.page.get_by_role("textbox", name="Ваш ответ").fill("x")
        self.rate()
        self.page.get_by_role("button", name="Сохранить стартовую пробу").click()
        expect(self.page.get_by_role("heading", name="Стартовая проба")).to_be_visible(timeout=800)
        expect(self.page.get_by_text("Напишите 2–4 коротких предложения.", exact=False)).to_be_visible()

    def test_editing_practice_clears_previous_self_check(self):
        self.open_lesson()
        self.reach_writing()
        message = self.page.get_by_role("textbox", name="Ваше сообщение")
        check = self.page.get_by_role("checkbox", name="Я сверил сообщение с критериями")
        message.fill("Hi, I'm Ali. I live in Tashkent.")
        check.check()
        message.fill("Hi, I'm Ali. I study English.")
        expect(check).not_to_be_checked(timeout=800)

    def test_import_cannot_complete_lesson_with_only_one_final_record(self):
        self.open_lesson()
        self.page.get_by_text("Резервная копия прогресса", exact=True).click()
        fixture = {"format": "lingua.foundation.my-first-day", "version": 1, "records": [{
            "id": "1" * 32, "activity": "immediate", "revision": 1, "type": "attempt",
            "at": int(COMPLETION.timestamp() * 1000),
            "value": {"text": "Hi Rosa. I study English. See you at eleven.", "ratings": [2, 2, 2, 2]},
        }]}
        self.page.get_by_label("Восстановить из файла").set_input_files({
            "name": "incomplete.json", "mimeType": "application/json", "buffer": json.dumps(fixture).encode()
        })
        expect(self.page.get_by_text("В копии нет предыдущих этапов занятия.")).to_be_visible(timeout=800)
        expect(self.page.get_by_role("heading", name="Стартовая проба")).to_be_visible()


if __name__ == "__main__":
    unittest.main()
