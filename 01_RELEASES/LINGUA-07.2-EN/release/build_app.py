from pathlib import Path
P=Path(__file__).parent
old=P/'previous'/'Lingua-Studio-7.1-English.html'
s=old.read_text();s=s.replace('LINGUA 7.1 · ENGLISH 1.1','LINGUA 7.2 · ENGLISH 1.2',1)
s=s.replace('</style>','''\n.vtable{border:1px solid #d9e2de;border-radius:9px;overflow:hidden}.vrow{display:grid;grid-template-columns:minmax(100px,1fr) minmax(160px,2.3fr) auto;align-items:center;gap:12px;padding:12px 14px;border-bottom:1px solid #e1e9e4}.vrow:last-child{border:0}.vrow:nth-child(odd){background:#f6f9f7}.vrow small{color:#617670}.vrow button{padding:6px 10px}@media(max-width:540px){.vrow{grid-template-columns:1fr auto;gap:5px 8px;padding:10px}.vrow>div:nth-child(2){grid-row:2;grid-column:1/-1}.vrow>button,.vrow>small:last-child{grid-row:1;grid-column:2}.vrow:has(>small:first-child)>div:nth-child(2){grid-column:1/-1}}\n</style>''',1)
s=s.replace('<script id="phon-data"','<script id="vocabulary-data" type="application/json">'+(P/'level3.json').read_text().replace('</','<\\/')+'</script><script id="phon-data"',1)
a=s.rfind('render();\n</script>');assert a>=0
s=s[:a]+(P/'vocabulary.js').read_text()+'\n'+s[a:]
(P/'Lingua-Studio-7.2-English.html').write_text(s)
