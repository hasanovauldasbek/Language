from pathlib import Path
p=Path(__file__).parent
s=(p/'base.html').read_text()
j=(p/'upgrade.js').read_text().replace('__BANK__',(p/'diagnostic.json').read_text()).replace('__OBJECTIVES__',(p/'objectives.json').read_text()).replace('__GRAMMAR__',(p/'grammar.json').read_text())
s=s.replace('};render();\n</script>', '};\n'+j+'\nrender();\n</script>')
assert 'const BANK=' in s
s=s.replace('V1.0 · Local-first','V2.0 · Local-first').replace('О версии 1.0','О версии 2.0').replace('112 учебных единиц:', 'Библиотека первой версии сохранена. Дополнительно: входная диагностика и 100-уровневый маршрут с 10 кейсами на язык. Базовая библиотека:')
s=s.replace('</style>',(p/'upgrade.css').read_text()+'\n</style>')
(p/'index.html').write_text(s)
