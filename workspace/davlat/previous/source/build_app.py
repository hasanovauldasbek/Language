from pathlib import Path
p=Path(__file__).resolve().parent.parent;s=p/'source';orig=(s/'Davlat-Xizmati-PRO.html').read_text();js=(s/'lab.js').read_text()
for tag,name in [('__CASES__','cases.json'),('__PORTFOLIO__','portfolio.json')]:js=js.replace(tag,(s/name).read_text().replace('</','<\\/'))
orig=orig.replace('DAVLAT<br>XIZMATI PRO</h1>','DAVLAT<br>XIZMATI PRO 2.0</h1>').replace('<title>Davlat Xizmati PRO</title>','<title>Davlat Xizmati PRO 2.0</title>')
orig=orig.replace('render();\n</script></body></html>',js+'\nrender();\n</script></body></html>');assert 'const CASES=' in orig and 'const PORTFOLIO=' in orig
(p/'Davlat-Xizmati-PRO-2.html').write_text(orig)
