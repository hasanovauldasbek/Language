from pathlib import Path
import json, re, html
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from translit import cyr,exceptions
P=Path(__file__).parent
exceptions.update({'byudjet':'бюджет','administrator':'администратор','identifikator':'идентификатор','integratsiya':'интеграция','integratsiyasi':'интеграцияси','integratsiya':'интеграция','funksional':'функционал','nofunksional':'нофункционал','funksiya':'функция','konsepsiya':'концепция','ssenariy':'сценарий','ssenariylar':'сценарийлар','brifing':'брифинг','portfel':'портфель','foiz':'фоиз','ijro':'ижро','iy':'ий','tahrir':'таҳрир','reyestr':'реестр','reyestrini':'реестрини','versiya':'версия','versiyasini':'версиясини','maxfiylik':'махфийлик','muvaffaqiyatli':'муваффақиятли','taqqoslash':'таққослаш','muvofiqlashtirish':'мувофиқлаштириш','shaxsiy':'шахсий','samaradorlik':'самарадорлик','yanada':'янада','ekspertiza':'экспертиза','ekspert':'эксперт','pasport':'паспорт','pasportida':'паспортида','pasportini':'паспортини','texnik':'техник','keys':'кейс','keysda':'кейсда','keysni':'кейсни','elektron':'электрон','Lex':'Lex','uz':'uz','identifikator':'идентификатор','maʼlumotnoma':'маълумотнома','monitoring':'мониторинг','strategiya':'стратегия','strategiyani':'стратегияни','identifikator':'идентификатор'})
# Preserve Latin labels, URLs, group IDs and technical acronyms, not transliterate them.
def cy(s):
    hold={}
    def keep(m):
        k=f'§{len(hold)}§';hold[k]=m.group();return k
    s=re.sub(r'https?://[^\s]+|Lex\.uz|\b[ABC]\b',keep,s)
    s=cyr(s)
    for k,v in hold.items():s=s.replace(k,v)
    return s
less=[]; stages=[]
for line in (P/'lessons.txt').read_text().splitlines():
    if line.startswith('@'):
        t,r=line[1:].split('|');stages.append({'lot':t,'cyr':cy(t),'ru':r})
    else:
        t,w,m,a=line.split('|'); less.append({'id':len(less)+1,'stage':len(stages)-1,'lot':{'title':t,'words':w.split(', '),'model':m,'task':a},'cyr':{'title':cy(t),'words':[cy(x) for x in w.split(', ')],'model':cy(m),'task':cy(a)}})
assert len(less)==100 and len(stages)==10

def load(name):
    out=[]
    for l in (P/name).read_text().splitlines():
        a,b,d=l.split('|');out.append({'lot':[a,b,d],'cyr':[cy(a),cy(b),cy(d)]})
    return out
case=load('capstone.txt');models=load('templates.txt');assert len(case)==20 and len(models)==10
pairs=[('hujjat','xujjat'),('hisobot','xisobot'),('xabar','habar'),('masʼul','masul'),('maʼlumot','malumot'),('eʼtibor','etibor'),('muammo','muamo'),('muvaffaqiyat','muvafaqiyat'),('har bir','harbir'),('toʻgʻri','togri'),('qishloqqa','qishloqga'),('tashabbus','tashabus')]
quiz=[{'lot':list(x),'cyr':[cy(y) for y in x]} for x in pairs]
D={'stages':stages,'lessons':less,'case':case,'models':models,'quiz':quiz}
(P/'data.json').write_text(json.dumps(D,ensure_ascii=False,indent=2))
for n,f in [('N','NotoSans-Regular.ttf'),('B','NotoSans-Bold.ttf'),('I','NotoSans-Italic.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/noto/'+f))
W,H=A4;M=44;R=W-M;INK='#163B34';MUT='#526561';LINE='#B2C1BC';LIGHT='#E1E9E5'
def text(c,x,y,s,sz=11,font='N',col=INK):
    c.setFillColor(HexColor(col));c.setFont(font,sz);c.drawString(x,H-y,s)
def wrap(c,s,x,y,sz=11,font='N',col=INK,width=R-M,lead=None):
    lead=lead or sz*1.48;line=''
    for w in s.split():
        q=(line+' '+w).strip()
        if line and pdfmetrics.stringWidth(q,font,sz)>width:text(c,x,y,line,sz,font,col);y+=lead;line=w
        else:line=q
    if line:text(c,x,y,line,sz,font,col);y+=lead
    return y
def line(c,y,col=LINE):c.setStrokeColor(HexColor(col));c.setLineWidth(.55);c.line(M,H-y,R,H-y)
def label(c,y,s):text(c,M,y,s,9,'B',MUT);return y+19
def block(c,y,l,s,sz=11):return wrap(c,s,M,label(c,y,l),sz)+11
def lines(c,y,n,step=23,trace=None):
    for i in range(n):
        yy=y+i*step;line(c,yy)
        if trace and i==0:
            c.setDash(2,3);line(c,yy-12,LIGHT);c.setDash();wrap(c,trace,M+4,yy-3, min(16,(R-M-8)/max(pdfmetrics.stringWidth(trace,'I',1),1)), 'I','#A1ADA8')
    return y+n*step

def frame(c,p,total,script,title,kicker):
    c.setFillColor(HexColor(INK));c.rect(0,H-7,W,7,fill=1,stroke=0)
    text(c,M,32,'DAVLAT XIZMATI PRO  /  LINGUA STUDIO',10,'B');text(c,M,50,('КИРИЛЛ' if script=='cyr' else 'LOTIN')+'  /  '+kicker,9,'N',MUT)
    c.setFont('N',9);c.drawRightString(R,H-32,f'{p:03d} / {total:03d}')
    y=wrap(c,title,M,81,22,'B',lead=27)+6;line(c,y);line(c,788);text(c,M,808,'УЧЕБНЫЙ МАТЕРИАЛ • НЕ ОФИЦИАЛЬНЫЙ БЛАНК',8,'N',MUT);return y+23

def footer(c,y):
    assert y<780,y;c.showPage()
for sc in ('lot','cyr'):
    tr=cy if sc=='cyr' else lambda s:s
    c=canvas.Canvas(str(P/f'Davlat-PRO-{sc.upper()}-Workbook-131p.pdf'),pagesize=A4,pageCompression=1);c.setTitle('Davlat Xizmati PRO — '+sc)
    y=frame(c,1,131,sc,tr('Boshlangʻich diagnostika'), '00 / START')
    y=block(c,y,'МЕТОДИКА','Сначала пройдите диагностику без подсказок. Затем пишите по образцу правой рукой, отдельно тренируйте левую руку, воспроизводите слова по памяти, составляйте собственный текст. Сравнивайте работу с образцом, а не скорость рук.')
    y=block(c,y,'1 / '+tr('Soʻzlar'),tr('davlat, idora, hujjat, masʼul, hisobot, maʼlumot, murojaat, topshiriq'),15)
    y=lines(c,y+12,3)
    y=block(c,y,'2 / '+tr('Mustaqil yozuv'),tr('Oʻzingiz ishlaydigan yoki shartli tashkilotni 40–60 soʻz bilan tasvirlang. Nomi, faoliyati va vazifasini ajrating.'))
    y=lines(c,y+10,6)
    y=block(c,y,'3 / САМООЦЕНКА','Орфография ___/5   Ясность ___/5   Структура ___/5.  Скорость печати измерьте в приложении.');footer(c,y)
    for q in less:
        d=q[sc];y=frame(c,q['id']+1,131,sc,d['title'],f'{q["id"]:02d} / {stages[q["stage"]][sc]}')
        y=block(c,y,tr('Tayanch soʻzlar'),'  ·  '.join(d['words']),18 if q['id']<=20 else 14)
        y=block(c,y,tr('Namuna'),d['model'],12)
        if q['id']<=20:
            y=label(c,y,tr('Oʻng qoʻl'));y=lines(c,y+12,3,trace='  '.join(d['words'][:2]));y=label(c,y+2,tr('Chap qoʻl'));y=lines(c,y+12,3,trace='  '.join(d['words'][:2]));y=block(c,y,tr('Xotira va amaliy mashq'),d['task'])
        else:
            y=block(c,y,tr('Mustaqil topshiriq'),d['task'],12);y=block(c,y,tr('Tekshiruv'),tr('Faktni taxmindan ajrating. Soʻz imlosini, gapning aniqligini va topshiriq talablarini tekshiring.'),10)
        y=label(c,y+4,tr('Yozma javob'));n=max(3,int((721-y-12)/23));y=lines(c,y+12,n)
        text(c,M,755,'Дата: __________   Самооценка: ___ / 10   Повтор: __________',9,'N',MUT);footer(c,max(y,760))
    for i,m in enumerate(models):
        a,b,d=m[sc];y=frame(c,102+i,131,sc,a,'SHABLON / '+str(i+1))
        y=block(c,y,tr('Hujjat tuzilmasi'),b,12);y=block(c,y,tr('Toʻldirilgan oʻquv namunasi'),d,12);y=block(c,y,tr('Mustaqil mashq'),tr('Namunani oʻz soʻzlaringiz bilan qayta yozing. Shartli faktlarni almashtiring va manbalarni alohida qayd eting.'))
        y=lines(c,y+13,max(4,int((750-y-13)/24)),24);footer(c,y)
    for i,m in enumerate(case):
        a,b,d=m[sc];y=frame(c,112+i,131,sc,a,f'100 / HISOBOT {i+1:02d}/20')
        y=block(c,y,tr('Boshlangʻich maʼlumot va namuna'),b,12);y=block(c,y,tr('Mustaqil hisobot boʻlimi'),d,12)
        y=label(c,y+5,tr('Matn loyihasi'));y=lines(c,y+12,max(5,int((723-y-12)/24)),24);text(c,M,757,'Факты проверены: ___   Источники: ___   Редактура: ___',9,'N',MUT);footer(c,max(y,761))
    c.save()
    print(sc,'131 pages')
# App built from template and exact same bank.
(P/'Davlat-Xizmati-PRO.html').write_text((P/'app-template.html').read_text().replace('__DATA__',json.dumps(D,ensure_ascii=False).replace('</','<\\/')))
