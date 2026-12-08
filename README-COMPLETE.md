# LINGUA STUDIO — полный комплект 1.21 для Codex

Только LINGUA STUDIO из этой переписки. NEURO STUDIO не включён. Все ZIP — обычные независимые архивы, каждый ≤30 МиБ. Сохраняйте исходную рабочую папку Codex отдельно. Не распаковывайте поверх изменённой разработки.

## Сборка
1. Скачайте все 24 ZIP из реестра, `ASSEMBLE-LINGUA.py`, `COMPLETE-MANIFEST.json`, `README-COMPLETE.md` и `COMPLETE-AUDIT.txt` в одну папку.
2. Проверка доставки: `python ASSEMBLE-LINGUA.py --verify-only`.
3. Полная сборка: `python ASSEMBLE-LINGUA.py --output LINGUA-STUDIO-VERIFIED-1.21`.
4. Откройте `START-ALL-LANGUAGES.html` в новом корне; для разработки — `workspace/`, прочитайте `AGENTS.md`, `STATUS.md`, `PLANS.md`, `START-CODEX.md`, `docs/04-ROADMAP-20.md`.
5. Необязательное восстановление отдельных исторических мастер-архивов: из нового корня `python tools/restore_split_snapshot.py 1.0 historical-zips/LINGUA-STUDIO-MASTER-1.0.zip` (аналогично 1.1–1.21). Можно передать `--snapshot 1.0 --snapshot 1.21` при сборке. Исторические файлы идентичны по SHA-256; ZIP-контейнеры могут отличаться.

## Содержание
- `01_RELEASES/`: все языки и исторические релизы; `02_EVIDENCE/`, `03_MANAGEMENT/`: протоколы, исходные реестры, планы.
- `workspace/`: отдельная редактируемая копия (1180 исходных файлов, плюс служебные данные, включая входные английские ZIP).
- `baseline/`: оригинальный ENGLISH-2.4-Grammar-complete.zip восстановлен побайтно, реестры и карты 22 исторических снимков.
- `recovered_originals/folders/`: 609 доступных исходных файлов из рабочих папок и отдельных результатов этой переписки; `recovered_originals/standalone-zips/`: 30 релизов (16 исходных ZIP побайтно и 14 с идентичным содержимым).
- `docs/`, `tools/`, `evidence/`: история, архитектура, 20 этапов, тестирование, запуск, миграция, рабочие инструкции Codex.

## Следующая работа
MASTER 1.21 / ENGLISH 2.4.10 — текущая база. Русский 5.0, узбекский 6.0 (кириллица и латиница), DAVLAT PRO 1–3, английские ранние выпуски и 25 грамматических академий сохранены. После сверки выполнить Foundation Audit, затем инженерную дорожную карту 20 этапов; следующий содержательный английский выпуск 2.5 Time, Events & Experience. Облачные улучшения Codex не входят в этот архив: они находятся в вашей рабочей среде, их нужно сохранять и сравнивать отдельно. История изложена в документации, это не дословный экспорт сообщений. Windows, физический микрофон и печать не проверены; независимая лингвистическая экспертиза не проводилась. Не выдавать восстановление файлов за проверку всех функций.

## Реестр

| ZIP | МиБ |
|---|---:|
| 00-CODEX-CORE.zip | 7.09 |
| 01-RUSSIAN-5.zip | 8.02 |
| 02-UZBEK-6.zip | 19.68 |
| 03-DAVLAT-PRO.zip | 15.25 |
| 04-ENGLISH-01.zip | 26.81 |
| 04-ENGLISH-02.zip | 5.72 |
| 05-ENGLISH-01.zip | 26.78 |
| 05-ENGLISH-02.zip | 18.65 |
| 06-HISTORY-01.zip | 26.41 |
| 06-HISTORY-02.zip | 18.73 |
| 07-GRAMMAR-HISTORY-2.4.6.zip | 24.63 |
| 08-HISTORY-01.zip | 26.76 |
| 08-HISTORY-02.zip | 3.87 |
| 09-HISTORY-01.zip | 26.75 |
| 09-HISTORY-02.zip | 9.57 |
| 10-HISTORY-01.zip | 26.79 |
| 10-HISTORY-02.zip | 15.81 |
| 11-GRAMMAR-2.4.10-PARTS-01-13.zip | 19.73 |
| 12-GRAMMAR-01.zip | 22.90 |
| 12-GRAMMAR-02.zip | 13.75 |
| ENGLISH-24-ORIGINAL-01.zip | 29.00 |
| ENGLISH-24-ORIGINAL-02.zip | 28.26 |
| LINGUA-RECOVERY-SCRIPTS.zip | 1.00 |
| 13-ORIGINAL-WORK-FOLDERS.zip | 10.99 |
