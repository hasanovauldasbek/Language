from pathlib import Path
import json,re,sys
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from translit import cyr,exceptions
P=Path(__file__).parent; OUT=P.parent
exceptions.update({'konsepsiyasi':'концепцияси','konsepsiyasini':'концепциясини','konsepsiyani':'концепцияни','funksional':'функционал','agentlik':'агентлик','elektron':'электрон','elektronlashtirish':'электронлаштириш','reyestr':'реестр','reyestrini':'реестрини','reyestrida':'реестрида','interfeysda':'интерфейсда','interfeys':'интерфейс','iyun':'июнь','iyul':'июль','avgust':'август','sentabr':'сентябрь','direktor':'директор','kompyuter':'компьютер','kompyuterlarni':'компьютерларни','kompyuterga':'компьютерга','kompyuterni':'компьютерни','byudjet':'бюджет','variantni':'вариантни','variantlar':'вариантлар','doklad':'доклад','dokladda':'докладда','rol':'роль','rollar':'роллар','rolidagi':'ролидаги','tahrirlaydi':'таҳрирлайди','tahrir':'таҳрир','tahriri':'таҳрири','texnik':'техник','normativ':'норматив','dinamika':'динамика','protokol':'протокол','strategiya':'стратегия','format':'формат','foizi':'фоизи','foizni':'фоизни','foizga':'фоизга','foizdan':'фоиздан','taʼminlash':'таъминлаш','yigʻma':'йиғма','yoʻnalishlari':'йўналишлари','yoʻnalishi':'йўналиши','yoʻnalish':'йўналиш','yagona':'ягона','muvaffaqiyatli':'муваффақиятли','muvaffaqiyat':'муваффақият','izohda':'изоҳда','izoh':'изоҳ','aprel':'апрель','ssenariy':'сценарий','sinov':'синов','moliya':'молия','moliyaviy':'молиявий','muallif':'муаллиф','interfeys':'интерфейс','maʼmuriy':'маъмурий','rejalashtirilmoqda':'режалаштирилмоқда','integratsiya':'интеграция','keysida':'кейсида','keysining':'кейсининг','keys':'кейс','ehtimolligi':'эҳтимоллиги'})
def normalize(s):
    return re.sub(r'([oOgG])[‘’]',r'\1ʻ',s).replace('’','ʼ').replace('‘','ʼ')
def cy(s):
    # preserve identifiers and single Latin group labels
    holds=[]
    def keep(m): holds.append(m.group());return f'§{len(holds)-1}§'
    s=re.sub(r'\b(?:FT-\d+|[ABC])\b',keep,s)
    s=cyr(s)
    for i,x in enumerate(holds): s=s.replace(f'§{i}§',x)
    # Case suffixes on month names are attached without the soft sign.
    return s.replace('июльга','июлга').replace('сентабргача','сентябргача').replace('сентабр','сентябр').replace('компйутер','компьютер').replace('сентябрьь','сентябрь')
keys='title direction facts good excellent pro lesson task alternate vocab'.split(); cases=[]
for i,l in enumerate((P/'cases.txt').read_text().splitlines()[1:],1):
    vals=[normalize(s).replace('~','\n') for s in l.split('|')];assert len(vals)==10,(i,len(vals));lot=dict(zip(keys,vals)); cases.append({'id':i,'level':21+(i-1)*4,'lot':lot,'cyr':{k:cy(v) for k,v in lot.items()}})
assert len(cases)==20
(P/'cases.json').write_text(json.dumps(cases,ensure_ascii=False,indent=2))
for name,file in [('N','NotoSans-Regular.ttf'),('B','NotoSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/noto/'+file))
W,H=A4;M=43;R=W-M;INK='#17392F';MUT='#53655E';LINE='#BAC8C1';ACC='#2A6753';LIGHT='#F0F5F1'
def text(c,x,y,s,sz=11,font='N',col=INK):
    c.setFillColor(HexColor(col));c.setFont(font,sz);c.drawString(x,H-y,s)
def wrap(c,s,x,y,sz=11,font='N',col=INK,width=R-M,lead=None):
    lead=lead or sz*1.5
    for p in s.split('\n'):
        line=''
        for w in p.split():
            q=(line+' '+w).strip()
            if line and pdfmetrics.stringWidth(q,font,sz)>width:text(c,x,y,line,sz,font,col);y+=lead;line=w
            else:line=q
        if line:text(c,x,y,line,sz,font,col);y+=lead
    return y

def rule(c,y):c.setStrokeColor(HexColor(LINE));c.setLineWidth(.5);c.line(M,H-y,R,H-y)
def block(c,y,label,s,sz=11):
    text(c,M,y,label,9,'B',ACC);return wrap(c,s,M,y+19,sz)+13

def blank(c,y,label,bottom=735,step=23):
    text(c,M,y,label,9,'B',ACC);y+=24
    while y<=bottom:rule(c,y);y+=step
    return y

def frame(c,p,n,title,sub,sc):
    c.setFillColor(HexColor(INK));c.rect(0,H-7,W,7,fill=1,stroke=0)
    text(c,M,31,'DAVLAT XIZMATI PRO  /  WRITING LAB 2.0',10,'B');c.setFont('N',9);c.drawRightString(R,H-31,f'{p:03d} / 120')
    text(c,M,49,('КИРИЛЛ' if sc=='cyr' else 'LOTIN')+f'  /  КЕЙС {n:02d}  /  '+sub,9,'N',MUT)
    y=wrap(c,title,M,81,22,'B',lead=28)+7;rule(c,y)
    rule(c,787);text(c,M,807,'УЧЕБНЫЙ МАТЕРИАЛ  •  ВСЕ ДАННЫЕ ВЫМЫШЛЕНЫ',8,'N',MUT)
    return y+22

def end(c,y):assert y<780,y;c.showPage()
for sc in ('cyr','lot'):
    c=canvas.Canvas(str(OUT/f'Davlat-PRO-2-{sc.upper()}-Practice-120p.pdf'),pagesize=A4,pageCompression=1);c.setTitle('Davlat PRO 2.0 - '+sc+' - practice')
    for q in cases:
        d=q[sc]; n=q['id']; p=(n-1)*6
        y=frame(c,p+1,n,d['title'],'01 / ИСХОДНЫЕ ДАННЫЕ',sc)
        y=block(c,y,'НАПРАВЛЕНИЕ',d['direction']);y=block(c,y,'ИСХОДНЫЕ ДАННЫЕ',d['facts'],12);y=block(c,y,'ОПОРНЫЕ СЛОВА',d['vocab'],14);y=block(c,y,'ВАША ЗАДАЧА',d['task'],11);y=block(c,y,'МЕТОДИКА','Прочитайте исходные данные. Выпишите факты отдельно от неизвестных сведений. Определите адресата, цель и ожидаемое решение. Не смотрите образцы до первой попытки.',10)
        y=blank(c,y,'ПЛАН: ЦЕЛЬ / ФАКТЫ / СТРУКТУРА / РЕШЕНИЕ');end(c,y)
        y=frame(c,p+2,n,d['title'],'02 / СРАВНЕНИЕ',sc)
        y=block(c,y,'01  /  ЯХШИ — ХОРОШИЙ',d['good'],13);y=block(c,y,'02  /  АЪЛО — ОТЛИЧНЫЙ',d['excellent'],13)
        y=block(c,y,'ЧЕМ ОНИ ОТЛИЧАЮТСЯ?','Подчеркните точные формулировки. Отметьте, какие сведения появились во втором варианте. Проверьте, не потеряны ли исходные факты. Выпишите две конструкции, которые можно использовать в других документах.',10)
        y=blank(c,y,'МОИ НАБЛЮДЕНИЯ И ПОЛЕЗНЫЕ КОНСТРУКЦИИ');end(c,y)
        y=frame(c,p+3,n,d['title'],'03 / ПРОФЕССИОНАЛЬНЫЙ ОБРАЗЕЦ',sc)
        y=block(c,y,'03  /  ПРОФЕССИОНАЛ ДАРАЖА',d['pro'],12);y=block(c,y,'МЕТОДИЧЕСКИЙ КЛЮЧ',d['lesson'],11);y=block(c,y,'РАЗБОР','Найдите факты, вывод, ограничения и предлагаемые действия. Если какого-либо элемента нет, объясните, нужен ли он в этом жанре. Укажите, что можно сократить без потери смысла.',10)
        y=blank(c,y,'МОЙ РЕДАКТОРСКИЙ КОММЕНТАРИЙ');end(c,y)
        y=frame(c,p+4,n,d['title'],'04 / УПРАВЛЯЕМАЯ ПРАКТИКА',sc)
        y=block(c,y,'ЗАДАНИЕ',d['task'],12);y=block(c,y,'ИСХОДНЫЕ ДАННЫЕ',d['facts'],11);y=block(c,y,'КАК ПИСАТЬ','Закройте предыдущие страницы. Напишите свою версию. Сохраните числа и ограничения; не копируйте образец дословно.',10)
        y=blank(c,y,'САМОСТОЯТЕЛЬНЫЙ ТЕКСТ',755,22);end(c,y)
        y=frame(c,p+5,n,d['title'],'05 / НОВАЯ СИТУАЦИЯ',sc)
        y=block(c,y,'НОВЫЕ ИСХОДНЫЕ ДАННЫЕ',d['alternate'],12);y=block(c,y,'ЗАДАНИЕ','Подготовьте документ того же жанра на основе новых данных. Не переносите факты из предыдущего кейса. Если данных недостаточно, явно обозначьте ограничение.',11)
        y=blank(c,y,'НОВЫЙ ДОКУМЕНТ / ЧЕРНОВИК',755,22);end(c,y)
        y=frame(c,p+6,n,d['title'],'06 / ФИНАЛЬНАЯ РЕДАКТУРА',sc)
        y=block(c,y,'ОЦЕНКА 0–5 ПО КАЖДОМУ КРИТЕРИЮ','Грамотность ___  /  Ясность и стиль ___  /  Структура ___\nТочность фактов ___  /  Польза для адресата ___  /  Полнота ___',10)
        y=block(c,y,'МЕТОДИЧЕСКИЙ КЛЮЧ',d['lesson'],10)
        y=blank(c,y,'ЧТО Я ИСПРАВИЛ И ПОЧЕМУ',y+85,22);y=blank(c,y+9,'ИТОГОВАЯ ВЕРСИЯ',735,22)
        text(c,M,760,'Итог: ___ / 30    Дата: __________    Повтор: __________',9,'N',MUT);end(c,max(y,761))
    c.save()
print('Generated 2 x 120 pages; 20 cases x 3 sample grades')
portfolio=[]
for l in (P/'portfolio.txt').read_text().splitlines():
    a,b,h,t,n=l.split('|'); lot={k:normalize(v).replace('~','\n') for k,v in zip(['title','direction','header','body','note'],[a,b,h,t,n])};portfolio.append({'lot':lot,'cyr':{k:(v if k=='note' else cy(v)) for k,v in lot.items()}})
(P/'portfolio.json').write_text(json.dumps(portfolio,ensure_ascii=False,indent=2))
for sc in ('cyr','lot'):
    c=canvas.Canvas(str(OUT/f'Davlat-PRO-2-{sc.upper()}-Model-Documents-7p.pdf'),pagesize=A4,pageCompression=1)
    c.setTitle('Davlat PRO 2.0 / Model Documents '+sc)
    for i,q in enumerate(portfolio,1):
        d=q[sc];c.setFillColor(HexColor(INK));c.rect(0,H-7,W,7,fill=1,stroke=0);text(c,M,31,'DAVLAT XIZMATI PRO / MODEL DOCUMENTS',10,'B');c.setFont('N',9);c.drawRightString(R,H-31,f'{i:02d} / 07');text(c,M,49,'УЧЕБНЫЙ ОБРАЗЕЦ / '+('КИРИЛЛ' if sc=='cyr' else 'LOTIN'),9,'N',MUT)
        y=wrap(c,d['title'],M,80,21,'B',lead=26)+8;rule(c,y);y+=22
        y=wrap(c,d['header'],M,y,10.7,'B',lead=15)+15
        for para in d['body'].split('\n'):
            font='B' if para.isupper() else 'N'; y=wrap(c,para,M,y,10.4,font,lead=15.1)+4
        y+=6;rule(c,y);y+=18;y=block(c,y,'КОММЕНТАРИЙ РЕДАКТОРА',d['note'],9.3)
        assert y<780,(i,sc,y);rule(c,787);text(c,M,807,'УЧЕБНЫЙ МАТЕРИАЛ  •  НЕ ОФИЦИАЛЬНЫЙ БЛАНК',8,'N',MUT);c.showPage()
    c.save()
