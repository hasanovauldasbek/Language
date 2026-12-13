# Начало работы с LINGUA STUDIO

Для занятий запустите `OPEN-SITE.bat` на Windows или `python tools/serve_site.py` из папки проекта. Сайт открывается по постоянному адресу `http://127.0.0.1:8766/`. С главной страницы доступны [My first day](workspace/english-foundation/index.html), остальные тренажёры и [каталог тетрадей](START-ALL-WORKBOOKS.html). Процесс запуска работает до закрытия окна или `Ctrl+C`.

Браузер хранит прогресс отдельно для каждого адреса. Если раньше вы занимались на другом локальном порту, откройте сайт на том же номере через `python tools/serve_site.py --port` с прежним номером, экспортируйте профиль из курса и загрузите его с постоянного адреса. Для другого компьютера используйте экспорт и импорт JSON курса.

Для разработки прочитайте [состояние](STATUS.md), [архитектуру](docs/ARCHITECTURE.md) и [20 этапов](docs/04-ROADMAP-20.md). Редактируемые файлы находятся в `workspace/`.

## Рабочая версия тренажёров

Источники «My first day» расположены рядом с его `index.html`. Урок использует существующие материалы Foundation. Самостоятельная проба открывается через семь суток после сохранения итоговой работы. Время отсчитывается по часам устройства.

Регенерация остальных активных входов производится из корня Git-репозитория.

```powershell
python workspace/lingua2/build.py
python workspace/russian/source/build_app.py
python workspace/uzbek/source/build_app.py
python workspace/english24/build_active.py
python workspace/grammar/build-unified.py
python tools/rebuild/build_portal.py
```

Для проверки интерактивных сценариев при установленных Python Playwright и Chromium запустите `python -m unittest discover -s tests -v`.

## Повторная сборка из исходных ZIP

Команды рассчитаны на PowerShell, запущенный в папке с исходными архивами. Требуется Python 3.10 или новее.

```powershell
python "LINGUA STUDIO RESTORED/tools/rebuild/assemble_restored.py" --verify-only
python "LINGUA STUDIO RESTORED/tools/rebuild/assemble_restored.py" --output "LINGUA STUDIO RESTORED NEW"
```

Если исходный `LINGUA-STUDIO-MASTER-1.8.zip` сохранён в папке восстановления, добавьте его к команде сборки через `--master-archive "LINGUA STUDIO RESTORED/baseline/originals/LINGUA-STUDIO-MASTER-1.8.zip"`. Скрипт проверит этот ZIP по историческому реестру и возьмёт только совпадающие файлы. Когда появится `00-CODEX-CORE.zip`, положите его рядом с остальными частями перед сборкой.

## Проверка собранной папки

```powershell
cd "LINGUA STUDIO RESTORED"
python tools/check_site.py
```

Команда проверяет локальные ссылки портала и хеши оригиналов и печатных копий. [Страница состояния](STATUS.html) и [реестры сборки](02_EVIDENCE/LOCAL-BUILD.json) помогают проверять состав архива и отслеживать недостающие исторические файлы.
