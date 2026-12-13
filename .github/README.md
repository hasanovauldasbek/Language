# LINGUA STUDIO

Языковые тренажёры, прописи и 257 печатных PDF. В репозитории находятся сайт, редактируемые исходники, исторические релизы и материалы восстановления.

[Пройти My first day онлайн](https://hasanovauldasbek.github.io/Language/) · [Открыть тетрадь урока](https://hasanovauldasbek.github.io/Language/workbook.html)

[Тетради онлайн](https://hasanovauldasbek.github.io/Language/workbooks.html) · [Аудит и план обновления тетрадей](../docs/WORKBOOK-AUDIT.md) · [Обзор исследований](../docs/WORKBOOK-RESEARCH.md)

## Получить актуальную копию

[Скачать ZIP ветки `main`](https://github.com/hasanovauldasbek/Language/archive/refs/heads/main.zip) или клонировать репозиторий для работы с историей изменений.

```sh
git clone https://github.com/hasanovauldasbek/Language.git
cd Language
```

Из уже клонированной папки выполните `git pull --ff-only`, чтобы получить обновления.

## Запустить тренажёры

На Windows `OPEN-SITE.bat` запускает систему через локальный HTTP при наличии Python. На других системах выполните `python3 tools/serve_site.py`. Для сохранения используйте постоянный адрес `http://127.0.0.1:8766/`. Из главного меню можно начать урок My first day, вернуться к практике или открыть тетради. [Инструкция по запуску и переносу профиля](../START-CODEX.md)

- [Печатные PDF и их реестр](../PRINT_WORKBOOKS/)
- [Редактируемый код тренажёров](../workspace/)
- [Исторические релизы](../01_RELEASES/) и [отдельные ZIP](../recovered_originals/standalone-zips/)
- [Состояние проекта](../STATUS.md) и [план на 20 этапов](../docs/04-ROADMAP-20.md)
- [Мастер-план развития](../MASTER-PLAN.md) и [Foundation Audit](../docs/FOUNDATION-AUDIT.md)
- [Реестр недостающих оригиналов](../02_EVIDENCE/MISSING-ORIGINALS.tsv)

## Восстановление и проверка

Исходный установочный ZIP и доступные части передачи находятся в `baseline/transfer-zips/`. По SHA‑256 совпали 26 частей из 27. Для полной исторической сверки требуется `00-CODEX-CORE.zip`. Текущая рабочая сборка содержит сохранённые тренажёры и тетради. [Отчёт проверки](../02_EVIDENCE/VERIFICATION-2026-12-08.md)

```sh
python tools/check_site.py
python tools/rebuild/assemble_restored.py --source baseline/transfer-zips --verify-only
```

Чтобы повторить сборку из исходных ZIP, выполните команду из корня репозитория.

```sh
python tools/rebuild/assemble_restored.py --source baseline/transfer-zips --master-archive baseline/originals/LINGUA-STUDIO-MASTER-1.8.zip --output ../Language-rebuilt
```

Текущая база разработки — MASTER 1.21 / ENGLISH 2.4.10. Порядок изменения курсов описан в [START-CODEX.md](../START-CODEX.md).
