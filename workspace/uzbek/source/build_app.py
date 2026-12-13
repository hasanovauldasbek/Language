from pathlib import Path


source = Path(__file__).resolve().parent
template = (source / "app-template.html").read_text(encoding="utf-8")
curriculum = (source / "curriculum.json").read_text(encoding="utf-8").replace("</", "<\\/")
progress = (source / "progress.js").read_text(encoding="utf-8").replace("</", "<\\/")
html = template.replace("__PROGRESS__", progress).replace("__DATA__", curriculum)
(source.parent / "Lingua-Studio-6-Uzbek.html").write_text(html, encoding="utf-8", newline="\n")
