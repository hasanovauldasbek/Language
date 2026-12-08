from pathlib import Path
P=Path(__file__).resolve().parent
s=(P/'previous/Davlat-Xizmati-PRO-2.html').read_text();js=(P/'academy.js').read_text().replace('__LEVELS__',(P/'levels.json').read_text()).replace('__RESEARCH__',(P/'research.json').read_text())
assert '\nrender();\n</script>' in s
s=s.replace('\nrender();\n</script>','\n'+js+'\nrender();\n</script>');s=s.replace('XIZMATI PRO 2.0</h1>','XIZMATI PRO 3.0</h1>').replace('<title>DAVLAT XIZMATI PRO 2.0','<title>DAVLAT XIZMATI PRO 3.0')
s=s.replace('</style>','\n#flevel{max-width:100%;width:100%} .row label{min-width:0;max-width:100%} .row{min-width:0} #view button{max-width:100%;white-space:normal}\n</style>',1)
(P/'Davlat-Xizmati-PRO-3.html').write_text(s)
