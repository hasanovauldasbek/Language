"""Regression checks for the active course entry points (Playwright + Chromium)."""

from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import subprocess
import sys
from threading import Thread
import unittest

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
RUSSIAN = '/workspace/russian/Lingua-Studio-5-Russian.html'
FOUNDATION = '/workspace/english24/English-International-2.4-Grammar.html'
GRAMMAR = '/workspace/grammar/UNIFIED-GRAMMAR-2.4.10.html'


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class LearningReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory=ROOT))
        cls.thread = Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.address = f'http://127.0.0.1:{cls.server.server_port}'
        cls.driver = sync_playwright().start()
        cls.browser = cls.driver.chromium.launch(headless=True)

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.driver.stop()
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def setUp(self):
        self.context = self.browser.new_context()
        self.addCleanup(self.context.close)
        self.context.route('**/*', lambda route: route.continue_() if route.request.url.startswith(self.address + '/') else route.abort())

    def open(self, route):
        page = self.context.new_page()
        page.goto(self.address + route, wait_until='load')
        return page

    def russian_draft(self, page, text):
        page.locator('#r5page').select_option('4')
        page.locator('[data-r5practice="write"]').click()
        page.locator('#r5draft').fill(text)

    def test_launcher_restarts_at_the_same_browser_address(self):
        def launch():
            with subprocess.Popen(
                [sys.executable, '-B', str(ROOT / 'tools/serve_site.py'), '--no-open'],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            ) as proc:
                try:
                    address = proc.stdout.readline().strip()
                    if not address:
                        self.fail(proc.stderr.read())
                    return address
                finally:
                    proc.terminate()

        self.assertEqual(launch(), launch(), 'Restarting the launcher changed the storage origin')

    def test_archived_lingua_theme_cannot_erase_active_russian_draft(self):
        archival = self.open('/01_LINGUA_1/release/Lingua-Studio-1.html')
        russian = self.open(RUSSIAN)
        self.russian_draft(russian, 'Свежий черновик')
        archival.locator('#theme').click()
        russian.reload()
        russian.locator('#r5page').select_option('4')
        russian.locator('[data-r5practice="write"]').click()
        self.assertEqual(russian.locator('#r5draft').input_value(), 'Свежий черновик')

    def test_russian_continue_restores_previous_lesson_and_writing_mode(self):
        russian = self.open(RUSSIAN)
        self.russian_draft(russian, 'Четвёртый урок')
        russian.reload()
        russian.locator('#r5continue').click()
        self.assertEqual(russian.locator('#r5page').input_value(), '4')
        self.assertEqual(russian.locator('#r5draft').input_value(), 'Четвёртый урок')

    def test_workbook_search_and_russian_lesson_open_the_matching_edition(self):
        library = self.open('/START-ALL-WORKBOOKS.html')
        query = library.get_by_role('searchbox')
        visible = library.locator('.books-table tbody tr:visible')
        query.fill('уровень 1 кириллица')
        names = visible.locator('th a').all_text_contents()
        self.assertIn('UZ-CYR-Level-01-100p.pdf', names)
        self.assertNotIn('UZ-LOT-Level-01-100p.pdf', names)
        self.assertNotIn('UZ-CYR-Level-11-100p.pdf', names)
        query.fill('ключ к артиклям')
        self.assertIn('Grammar-03-Answer-Key-20p.pdf', visible.locator('th a').all_text_contents())

        library.get_by_role('link', name='Открыть урок 2.31', exact=True).click()
        self.assertEqual(library.locator('#r5page').input_value(), '31')
        for name in ('Тетрадь к уроку', 'Ключ'):
            link = library.get_by_role('link', name=name, exact=True)
            response = self.context.request.get(link.evaluate('(element) => element.href'))
            self.assertTrue(response.ok)
            self.assertTrue(response.body().startswith(b'%PDF-'))

    def test_foundation_checks_the_targeted_case_and_punctuation(self):
        english = self.open(FOUNDATION)
        english.locator('[data-page="foundation"]').click()
        english.locator('#funit').select_option('10')
        english.locator('[data-ftab="Grammar"]').click()
        english.locator('[data-answer="g0"]').fill('i')
        english.locator('[data-answer="g2"]').fill('writes')
        english.locator('#fcheck').click()
        self.assertTrue(english.locator('#fmsg').inner_text().startswith('1/3'))
        english.locator('[data-answer="g0"]').fill('I')
        english.locator('[data-answer="g1"]').fill('?')
        english.locator('#fcheck').click()
        self.assertTrue(english.locator('#fmsg').inner_text().startswith('3/3'))

    def test_foundation_accepts_equivalent_forms_for_my_first_day(self):
        english = self.open(FOUNDATION)
        english.locator('[data-page="foundation"]').click()
        english.locator('#funit').select_option('1')
        english.locator('[data-ftab="Reading"]').click()
        english.locator('[data-answer="r0"]').fill('He works in an office.')
        english.locator('[data-answer="r1"]').fill('at 9')
        english.locator('#fcheck').click()
        self.assertTrue(english.locator('#fmsg').inner_text().startswith('2/2'))
        english.locator('[data-answer="r1"]').fill('at ten')
        english.locator('#fcheck').click()
        self.assertTrue(english.locator('#fmsg').inner_text().startswith('1/2'))

    def test_foundation_second_tab_cannot_replace_the_saved_draft(self):
        first = self.open(FOUNDATION)
        second = self.open(FOUNDATION)
        for page in (first, second):
            page.locator('[data-page="foundation"]').click()
            page.locator('[data-ftab="Writing"]').click()
        first.locator('#fdraft').fill('My first draft stays saved.')
        first.wait_for_function("localStorage.getItem('lingua.en.foundation.v2.active')?.includes('My first draft')")
        second.locator('#fdraft').fill('A stale tab keeps this draft available for export.')
        second.wait_for_function("document.getElementById('fstorage')?.textContent.includes('Другая вкладка')", timeout=1500)
        self.assertEqual(second.locator('#fdraft').input_value(), 'A stale tab keeps this draft available for export.')
        first.reload()
        first.locator('[data-page="foundation"]').click()
        first.locator('[data-ftab="Writing"]').click()
        self.assertEqual(first.locator('#fdraft').input_value(), 'My first draft stays saved.')

    def test_english_checkpoint_keeps_unsubmitted_choice_after_reload(self):
        english = self.open(FOUNDATION)
        english.locator('[data-page="grammar-checkpoint"]').click()
        first = english.locator('#c5questions input[type="radio"]').first
        first.check()
        self.assertTrue(first.is_checked())
        english.reload()
        english.locator('[data-page="grammar-checkpoint"]').click()
        self.assertTrue(first.is_checked())

    def test_russian_rejects_corrupt_placement_without_replacing_draft(self):
        russian = self.open(RUSSIAN)
        self.russian_draft(russian, 'Сохранённая работа')
        russian.locator('[data-go="settings"]').first.click()
        russian.on('dialog', lambda dialog: dialog.accept())
        broken = {"version": 1, "events": [], "russian5": {"diag": {"recommend": -1}}}
        russian.locator('#file').set_input_files({
            'name': 'invalid.json', 'mimeType': 'application/json', 'buffer':json.dumps(broken).encode(),
        })
        russian.wait_for_function("document.getElementById('feedback').textContent.includes('Неверный формат')", timeout=1500)
        russian.reload()
        russian.locator('#r5continue').click()
        self.assertEqual(russian.locator('#r5draft').input_value(), 'Сохранённая работа')

    def test_russian_restores_a_valid_backup_and_resumes_its_lesson(self):
        russian = self.open(RUSSIAN)
        russian.locator('[data-go="settings"]').first.click()
        russian.on('dialog', lambda dialog: dialog.accept())
        backup = {"version": 1, "events": [], "russian5": {
            "drafts": {"1:5": "Работа из копии"},
            "cursor": {"level": 1, "page": 5, "mode": "write"},
            "diag": {"correct": 13, "recommend": 2, "date": "2026-12-13T10:00:00.000Z"},
        }}
        russian.locator('#file').set_input_files({
            'name': 'backup.json', 'mimeType': 'application/json', 'buffer':json.dumps(backup).encode(),
        })
        russian.wait_for_function("document.getElementById('feedback').textContent.includes('Копия восстановлена')", timeout=1500)
        russian.reload()
        russian.locator('#r5continue').click()
        self.assertEqual(russian.locator('#r5page').input_value(), '5')
        self.assertEqual(russian.locator('#r5draft').input_value(), 'Работа из копии')

    def test_russian_stale_tab_reports_the_unrestored_backup(self):
        current = self.open(RUSSIAN)
        outdated = self.open(RUSSIAN)
        self.russian_draft(current, 'Новый черновик из первой вкладки')
        current.wait_for_function("localStorage.getItem('lingua.russian.academy.v1')?.includes('Новый черновик')")
        outdated.locator('[data-go="settings"]').first.click()
        outdated.on('dialog', lambda dialog: dialog.accept())
        backup = {"version": 1, "events": [], "russian5": {"drafts": {"1:5": "Работа из копии"}}}
        outdated.locator('#file').set_input_files({
            'name': 'backup.json', 'mimeType': 'application/json', 'buffer':json.dumps(backup).encode(),
        })
        outdated.wait_for_function("document.getElementById('feedback').textContent.includes('Профиль изменён в другой вкладке')", timeout=1500)
        outdated.reload()
        outdated.locator('#r5continue').click()
        self.assertEqual(outdated.locator('#r5draft').input_value(), 'Новый черновик из первой вкладки')

    def test_checkpoint_rejects_marks_that_disagree_with_the_answer_key(self):
        english = self.open(FOUNDATION)
        english.locator('[data-page="grammar-checkpoint"]').click()
        answers = english.evaluate("JSON.parse(document.getElementById('c5data').textContent).map(q => (q.answer + 1) % q.options.length)")
        profile = {"schema":1,"bank":"english-2.4-levels-01-05","draft":[None]*80,
                   "last":{"answers":answers,"date":1254,"marks":[True]*80}}
        english.locator('#c5import').set_input_files({
            'name':'invalid.json','mimeType':'application/json','buffer':json.dumps(profile).encode(),
        })
        english.wait_for_function("document.getElementById('c5storage').textContent.includes('Импорт отклонён')", timeout=1500)
        self.assertEqual(english.locator('#c5prior').inner_text(), '')

    def test_active_english_previous_academy_link_reaches_archive(self):
        english = self.open(FOUNDATION)
        link = english.locator('a').filter(has_text='Открыть прежнюю академию ENGLISH 1.3')
        address = link.evaluate('(element) => element.href', timeout=1500)
        response = self.context.request.get(address)
        self.assertEqual(response.status, 200, address)

    def test_home_routes_to_the_pilot_and_active_course_builds(self):
        for route in ('/', '/START-ALL-LANGUAGES.html'):
            with self.subTest(route=route):
                portal = self.open(route)
                lesson = portal.get_by_role('link', name='Начать My first day', exact=True)
                self.assertEqual(lesson.count(), 1)
                self.assertEqual(lesson.get_attribute('href'), 'workspace/english-foundation/index.html')
                for path in (RUSSIAN, FOUNDATION, GRAMMAR, '/workspace/lingua2/index.html',
                             '/workspace/uzbek/Lingua-Studio-6-Uzbek.html'):
                    self.assertEqual(portal.locator(f'a[href="{path[1:]}"]').count(), 1, path)

    def test_grand_mastery_checks_required_punctuation(self):
        grammar = self.open(GRAMMAR)
        actual = grammar.evaluate('''() => {
            const items = examItems(2);
            const find = key => items.find(item => item.key === key);
            return [match('Where does he work!', find('01:9')), match(';.', find('22:1')),
                    match('Where does he work?', find('01:9')), match(';', find('22:1'))];
        }''')
        self.assertEqual(actual, [False, False, True, True])

    def test_grand_mastery_accepts_corresponding_fronted_clause(self):
        grammar = self.open(GRAMMAR)
        question = '''() => {
            const item = examItems(2).find(item => item.key === '01:10');
            return match('Because I am tired, I rest.', item);
        }'''
        self.assertTrue(grammar.evaluate(question))


if __name__ == '__main__':
    unittest.main()
