from pathlib import Path
P=Path(__file__).parent
s=(P/'base/Lingua-Studio-7-English.html').read_text();s=s.replace('LINGUA 7.0 · ENGLISH 1.0','LINGUA 7.1 · ENGLISH 1.1');s=s.replace('function status(){','function status(){',1)
# original data and all original functions retained. Extend after original definition, before first render.
a=s.rfind('render();\n</script>');assert a>=0
s=s[:a]+(P/'extension.js').read_text()+'\nrender();\n</script>'+s[a+len('render();\n</script>'):]
s=s.replace('<script id="data"', '<script id="phon-data" type="application/json">'+(P/'level2.json').read_text()+'</script><script id="phon-audio" type="application/json">'+(P/'audio.json').read_text()+'</script><script id="data"',1)
(P/'Lingua-Studio-7.1-English.html').write_text(s)
