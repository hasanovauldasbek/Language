"""Build the RU-ORTHO-01 pilot workbook, key and release manifest."""

import argparse
import csv
from hashlib import sha256
from pathlib import Path

import pymupdf as pdf

from content import AFTER, BEFORE, COPY_TEXTS, DICTATION, DICTATION_WORDS, EDIT, EDIT_PAIRS
from content import GUIDED, RECALL, SORT, WEEK, validate_content


ROOT = Path(__file__).resolve().parents[3]
LIBRARY = ROOT / 'PRINT_WORKBOOKS' / 'EDITIONS'
FOLDER = LIBRARY / 'RU-ORTHO-01-v1.0'
TITLE = 'Безударные гласные в корне'
EDITION = 'RU-ORTHO-01 · 1.0'
SOURCE = 'PRINT_WORKBOOKS/RUSSIAN/LINGUA-05-RU/RU-Level-02-100p.pdf'
INK, MUTED, LINE = (0.09, 0.13, 0.12), (0.29, 0.34, 0.32), (0.56, 0.61, 0.57)
LEFT, RIGHT, BOTTOM = 46, 549, 773


class Book:
    def __init__(self, fonts, part):
        self.document = pdf.open()
        self.document.set_metadata({'title': f'{TITLE} · {part}', 'author': 'LINGUA STUDIO'})
        self.fonts = fonts
        self.part = part

    def page(self, section, heading, instructions=''):
        self.current = self.document.new_page(width=595.28, height=841.89)
        for name, font in self.fonts.items():
            self.current.insert_font(fontname=name, fontfile=font)
        self.current.draw_line((LEFT, 50), (RIGHT, 50), color=LINE, width=0.8)
        self.current.insert_text((LEFT, 38), f'LINGUA STUDIO   /   {EDITION}   /   {self.part}',
                                 fontname='regular', fontsize=9, color=MUTED)
        self.current.draw_line((LEFT, 792), (RIGHT, 792), color=LINE, width=0.8)
        self.current.insert_text((LEFT, 812), f'{TITLE}  ·  Страница {len(self.document)}',
                                 fontname='regular', fontsize=9, color=MUTED)
        self.y = 64
        self.text(section, size=10, bold=True, color=MUTED, gap=7)
        self.text(heading, size=25, bold=True, gap=10)
        if instructions:
            self.text(instructions, gap=16)

    def text(self, value, *, size=12, bold=False, color=INK, gap=9):
        height = self.current.insert_textbox(pdf.Rect(LEFT, self.y, RIGHT, BOTTOM), value,
                                            fontsize=size, fontname='bold' if bold else 'regular',
                                            color=color, lineheight=1.28)
        if height < 0:
            raise ValueError(f'{self.part} page {len(self.document)} overflow: {value}')
        self.y = BOTTOM - height + gap

    def lines(self, count, spacing=28):
        for _ in range(count):
            self.y += spacing
            if self.y > BOTTOM:
                raise ValueError(f'{self.part} page {len(self.document)} writing space overflow')
            self.current.draw_line((LEFT, self.y), (RIGHT, self.y), color=LINE, width=0.55)
        self.y += 14

    def exercise(self, items):
        for number, item in enumerate(items, 1):
            self.text(f'{number}. {item.sentence}', size=13, bold=True, gap=5)
            self.text('Слово ______________________    Проверочное слово ______________________', size=10.5, gap=20)

    def save(self, destination):
        self.document.subset_fonts()
        self.document.save(destination, garbage=4, deflate=True, no_new_id=True)
        count = len(self.document)
        self.document.close()
        return count


def workbook(fonts, destination):
    book = Book(fonts, 'Тетрадь')
    book.page('РУССКИЙ 5.0   /   УРОВЕНЬ 02, УРОК 031', TITLE,
              'Проверяйте написание слова по ударению и применяйте правило в собственном тексте. '
              'Тетрадь подходит тем, кто уже читает и пишет кириллицей.')
    book.text('Как работать', size=16, bold=True)
    book.text('Сначала выполните стартовую пробу. Затем разберите примеры, потренируйтесь и проверьте себя по отдельному ключу. '
              'Итоговую пробу сделайте без подсказок. Отложенную страницу отложите до назначенной даты.')
    book.text('2   Стартовая проба\n3–6   Правило и тренировка\n7–9   Диктант, редактура и своё сообщение\n'
              '10–11   Почерк ведущей и другой рукой\n12–13   Итог и проверка через семь дней\n14   Лист результатов', size=13, gap=20)
    book.text('Языковые задания выполняйте привычной рукой. Пробу другой рукой можно пропустить. '
              'В листе результатов есть отдельные строки для орфографии, текста и разборчивости.')
    book.text('Дата начала ____________________      Имя или код ____________________', size=10.5)

    book.page('ПРОБА A', 'Что получается сейчас',
              'Впишите недостающую букву и запишите слово целиком. Рядом напишите проверочное слово. '
              'Работайте самостоятельно. Если сомневаетесь, оставьте место пустым.')
    book.exercise(BEFORE)
    book.text('Дата ____________________      Откройте ключ к этой пробе после итоговой.', size=11)

    book.page('ПРИМЕР', 'Как проверить гласную',
              'Измените форму слова или найдите однокоренное слово, в котором нужная гласная находится под ударением.')
    book.text('вода́ → во́ды → о → вода', size=20, bold=True)
    book.text('1. Прочитайте слово в предложении и поймите его смысл.\n'
              '2. Найдите форму или родственное слово с тем же корнем.\n'
              '3. Убедитесь, что ударение падает именно на проверяемую гласную.\n'
              '4. Запишите слово и прочитайте предложение целиком.', size=13, gap=18)
    book.text('сады́ → сад      трава́ → тра́вы', size=17, bold=True)
    book.text('Чередующиеся корни изучают по отдельным правилам. Если проверочного слова нет, '
              'уточните написание по орфографическому словарю.')
    book.text('Объясните своими словами, почему «во́ды» помогает написать «вода́».', bold=True)
    book.lines(2)

    book.page('ПРАКТИКА', 'Подберите проверку',
              'Выпишите слово с пропуском и заполните его. Подберите проверочное слово. '
              'Прочитайте оба слова вслух и отметьте ударение в проверочном.')
    book.exercise(GUIDED)
    book.text('Сверьтесь с ключом. В одной записи назовите букву, которую теперь можете объяснить.', bold=True)
    book.lines(2)

    book.page('ВОСПРОИЗВЕДЕНИЕ', 'Вспомните без подсказки',
              'Закройте страницу с правилом и ключ. Запишите слова и проверку по памяти. '
              'После сверки закройте ключ и ещё раз напишите те слова, где ошиблись.')
    book.exercise(RECALL)
    book.text('Повтор после сверки', bold=True)
    book.lines(2)

    book.page('ВЫБОР СПОСОБА', 'Ударение, словарь или правило',
              'Для каждого слова выберите действие. Если проверка ударением подходит, запишите проверочное слово. '
              'При сомнении поставьте вопросительный знак и разберите слово по ключу.')
    for word, _, _ in SORT:
        book.text(f'{word}    Ударение / словарь / отдельное правило  __________________________', size=12, gap=22)
    book.text('Выберите два слова с разными способами проверки. Объясните свой выбор.', bold=True)
    book.lines(3)

    book.page('ДИКТАНТ', 'Запишите услышанное',
              'Попросите партнёра открыть страницу 3 отдельного ключа и прочитать текст целиком, '
              'затем по предложениям. Перечитайте запись. Если вы занимаетесь один, переходите к редактуре.')
    book.lines(7)
    book.text('Когда партнёр назовёт четыре целевых слова, выпишите их и подберите проверочные.', bold=True)
    book.lines(3)

    book.page('РЕДАКТУРА', 'Найдите четыре ошибки',
              'Прочитайте текст. Подчеркните неверные слова. Запишите правильные варианты с проверкой, '
              'затем перепишите одно исправленное предложение.')
    book.text(EDIT, size=15, bold=True, gap=19)
    book.text('Слово после исправления                           Проверочное слово', size=11, bold=True)
    book.lines(4, spacing=34)
    book.text('Предложение после правки', bold=True)
    book.lines(3)

    book.page('СВЯЗНОЕ ПИСЬМО', 'Договоритесь о встрече',
              'Вы с соседом собираетесь ухаживать за двором. Напишите ему 3–4 предложения. '
              'Укажите когда и где встретиться, что взять и зачем. Используйте любые два слова из списка.')
    book.text('в…да     цв…ты     тр…ва', size=16, bold=True)
    book.text('План сообщения   Время и место  ·  Что взять  ·  Зачем', bold=True)
    book.lines(2)
    book.text('Ваше сообщение', bold=True)
    book.lines(6)
    book.text('После записи подчеркните два целевых слова и напишите рядом проверку.', size=11)
    book.lines(2)

    for label, instruction in (
        ('Ведущая рука', 'Выберите руку, которой обычно пишете. Это отдельная проба на разборчивость.'),
        ('Другая рука по желанию', 'Выберите другую руку, если хотите сравнить разборчивость. '
         'Пишите в удобном темпе. При дискомфорте остановитесь.'),
    ):
        book.page('ПОЧЕРК', label, instruction)
        book.text('Рука  правая / левая      Дата __________________', size=11)
        book.text('Подготовка. Напишите несколько знакомых букв на свободной строке.', bold=True)
        book.lines(2)
        book.text('Проба. Перепишите оба предложения. У этой работы печатный образец, способ соединения букв свободный.', bold=True)
        for sample in COPY_TEXTS:
            book.text(sample, size=18)
            book.lines(2, spacing=23)
        book.text('Попросите другого человека прочитать запись. Отметьте в листе результатов, '
                  'сколько букв он распознал и сколько всего букв было написано.', size=11)

    book.page('ПРОБА B', 'Итоговое задание',
              'В каждом предложении восстановите слово и запишите проверочное. '
              'Используйте ту же руку, что и в стартовой пробе. Ключ откройте после окончания.')
    book.exercise(AFTER)
    book.text('Дата ____________________      Новая проба назначена на ____________________', size=11)

    book.page('ПРОБА C', 'Новые слова через неделю',
              'Вернитесь через семь дней после итоговой пробы. Восстановите слова и запишите проверочные '
              'без конспекта и ключа. Затем сравните результаты A, B и C.')
    book.exercise(WEEK)
    book.text('Дата ____________________      Затем проверьте работу по отдельному ключу.', size=11)

    book.page('ЛИСТ РЕЗУЛЬТАТОВ', 'Что изменилось',
              'Для каждой пробы посчитайте правильные буквы и подходящие проверочные слова. '
              'У пропуска зафиксируйте ноль, а пропущенную целиком пробу оставьте без результата.')
    book.text('A   Дата __________    Буквы ____ / 6    Проверочные ____ / 6', size=13)
    book.text('B   Дата __________    Буквы ____ / 6    Проверочные ____ / 6', size=13)
    book.text('C   Дата __________    Буквы ____ / 6    Проверочные ____ / 6', size=13, gap=18)
    book.text('Сообщение   Адресат и задача ___ / 2   Порядок мыслей ___ / 2   Целевые слова ___ / 2', size=11)
    book.text('Почерк   Ведущая ____ распознано из ____ записанных, цель 30 букв.\n'
              'Другая ____ распознано из ____ записанных, цель 30 букв.', size=11, gap=18)
    book.text('Ошибка, которая повторилась', bold=True)
    book.lines(2)
    book.text('Что я проверю в следующем тексте', bold=True)
    book.lines(2)
    return book.save(destination)


def solutions(book, label, items):
    book.text(label, size=14, bold=True)
    book.text('\n'.join(f'{i}. {item.word} — {item.check}' for i, item in enumerate(items, 1)), gap=19)


def answer_key(fonts, destination):
    book = Book(fonts, 'Ключ')
    book.page('КЛЮЧ 1', 'Старт и практика',
              'Проверяйте букву и проверочное слово отдельно. Для проверки подходит любая форма или '
              'родственное слово с нужной гласной под ударением. Варианты ниже служат примерами.')
    solutions(book, 'Проба A · страница 2', BEFORE)
    solutions(book, 'Практика · страница 4', GUIDED)
    book.text('На странице 3 пример «вода́ — во́ды» показывает букву о под ударением в том же корне.')

    book.page('КЛЮЧ 2', 'Воспроизведение и выбор способа')
    solutions(book, 'Воспроизведение · страница 5', RECALL)
    book.text('Выбор способа · страница 6', size=14, bold=True)
    for _, word, explanation in SORT:
        book.text(f'{word} — {explanation}')

    book.page('КЛЮЧ 3', 'Диктант, редактура и сообщение')
    book.text('Диктант · страница 7', size=14, bold=True)
    book.text(DICTATION)
    book.text('Целевые слова', bold=True, gap=4)
    book.text(', '.join(f'{word} — {check}' for word, check in DICTATION_WORDS) + '.')
    book.text('Редактура · страница 8', size=14, bold=True)
    book.text('\n'.join(f'{wrong} → {word} — {check}' for wrong, word, check in EDIT_PAIRS))
    book.text('Сообщение · страница 9', size=14, bold=True)
    book.text('«Давай встретимся у клумбы в пять. Возьми бутылку воды. Польём цветы во дворе». '
              'Проверьте слова воды́ — во́ды и цветы́ — цвет. Допустимы самостоятельные сообщения с другими деталями.')
    book.text('Адресат и задача. Поставьте 2 за время, место, предмет и причину, 1 за часть условий и 0 за невыполненную задачу.\n'
              'Порядок мыслей. Поставьте 2 за ясное сообщение, 1 за частично связное и 0 за непонятное.\n'
              'Целевые слова. Дайте по баллу за каждое уместное и правильно написанное слово из списка.')

    book.page('КЛЮЧ 4', 'Итог и повтор через неделю',
              'Поставьте по одному баллу за верную букву и за подходящее проверочное слово. '
              'Сохраните первый результат, даже если затем исправили работу.')
    solutions(book, 'Проба B · страница 12', AFTER)
    solutions(book, 'Проба C · страница 13', WEEK)
    book.text('Почерк · страницы 10–11. Считайте распознанные буквы отдельно для каждой руки. '
              'Пробелы и знаки препинания в счёт не входят.')
    return book.save(destination)


def build(font_dir):
    validate_content()
    fonts = {'regular': font_dir / 'DejaVuSans.ttf', 'bold': font_dir / 'DejaVuSans-Bold.ttf'}
    FOLDER.mkdir(parents=True, exist_ok=True)
    work, key = FOLDER / 'workbook.pdf', FOLDER / 'answer-key.pdf'
    pages, key_pages = workbook(fonts, work), answer_key(fonts, key)
    row = {
        'id': 'RU-ORTHO-01', 'version': '1.0', 'course': 'Русский 5.0', 'lesson': '02.031',
        'language': 'ru', 'script': 'Cyrl', 'title': TITLE, 'status': 'pilot', 'source': SOURCE,
        'workbook': work.relative_to(ROOT).as_posix(), 'pages': pages, 'workbook_sha256': sha256(work.read_bytes()).hexdigest(),
        'key': key.relative_to(ROOT).as_posix(), 'key_pages': key_pages, 'key_sha256': sha256(key.read_bytes()).hexdigest(),
    }
    manifest = LIBRARY / 'CATALOG.csv'
    rows = []
    if manifest.is_file():
        with manifest.open(encoding='utf-8', newline='') as stream:
            rows = [entry for entry in csv.DictReader(stream) if (entry['id'], entry['version']) != (row['id'], row['version'])]
    with manifest.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, row, lineterminator='\n')
        writer.writeheader()
        writer.writerows([*rows, row])
    print(f'{EDITION}: {pages} workbook pages, {key_pages} key pages')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--font-dir', type=Path, required=True, help='Directory containing DejaVu Sans TTF files.')
    build(parser.parse_args().font_dir)
