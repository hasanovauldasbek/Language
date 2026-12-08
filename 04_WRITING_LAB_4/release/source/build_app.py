from pathlib import Path
p=Path(__file__).resolve().parent
base=p/'base.html'
if not base.exists(): base=Path('/mnt/data/Lingua-Studio-3.html')
s=base.read_text();js=(p/'module.js').read_text().replace('__DATA__',(p/'courses.json').read_text()).replace('__RULES__',(p/'rules.json').read_text());s=s.replace('Lingua Studio 3.0 · Writing & Motor Skills','Lingua Studio 4.0 · Writing Lab');needle='\nrender();\n</script></body></html>';assert needle in s;s=s.replace(needle,'\n'+js+needle);(p.parent/'Lingua-Studio-4.html').write_text(s);(p/'compiled-module.js').write_text(js)
