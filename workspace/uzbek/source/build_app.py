from pathlib import Path
p=Path(__file__).resolve().parent.parent
s=(p/'source/app-template.html').read_text().replace('__DATA__',(p/'source/curriculum.json').read_text().replace('</','<\\/'))
(p/'Lingua-Studio-6-Uzbek.html').write_text(s)
