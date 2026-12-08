from pathlib import Path
P=Path(__file__).parent
old=P/'previous'/'Lingua-Studio-7.2-English.html';s=old.read_text();s=s.replace('LINGUA 7.2 · ENGLISH 1.2','LINGUA 7.3 · ENGLISH 1.3',1)
s=s.replace('</style>','''\n.phraseTable{border:1px solid #d9e2de;border-radius:9px;overflow:hidden}.phraseRow{display:grid;grid-template-columns:minmax(135px,1.1fr) minmax(160px,2fr) auto;align-items:center;gap:12px;padding:12px 14px;border-bottom:1px solid #e1e9e4;overflow-wrap:anywhere}.phraseRow:last-child{border:0}.phraseRow:nth-child(odd){background:#f6f9f7}.phraseRow small{display:block;color:#617670}.phraseRow button{padding:6px 10px}@media(max-width:540px){.phraseRow{grid-template-columns:1fr auto;gap:5px 8px;padding:10px}.phraseRow>div:nth-child(2){grid-row:2;grid-column:1/-1}.phraseRow>button{grid-row:1;grid-column:2}}\n</style>''',1)
s=s.replace('<script id="vocabulary-data"','<script id="phrase-data4" type="application/json">'+(P/'level4.json').read_text().replace('</','<\\/')+'</script><script id="vocabulary-data"',1)
a=s.rfind('render();\n</script>');assert a>=0
s=s[:a]+(P/'phrases.js').read_text()+'\n'+s[a:];(P/'Lingua-Studio-7.3-English.html').write_text(s)
