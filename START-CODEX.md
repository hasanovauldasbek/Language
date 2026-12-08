# Начало работы с LINGUA STUDIO

Для занятий откройте [единый сайт](START-ALL-LANGUAGES.html) или [каталог тетрадей](START-ALL-WORKBOOKS.html). На Windows двойной щелчок по `OPEN-SITE.bat` открывает сайт по локальному HTTP. Процесс запуска работает до закрытия окна или `Ctrl+C`.

Для разработки прочитайте [состояние](STATUS.md), [архитектуру](docs/ARCHITECTURE.md) и [20 этапов](docs/04-ROADMAP-20.md). Редактируемые файлы находятся в `workspace/`.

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
