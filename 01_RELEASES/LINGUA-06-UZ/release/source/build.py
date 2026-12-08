from pathlib import Path
import re,json,collections,random
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor, white
ROOT=Path(__file__).resolve().parent.parent
SRC=ROOT/'source'; OUT=ROOT/'workbooks'
OUT.mkdir(exist_ok=True)
raw=(SRC/'topics.txt').read_text().replace('muammо','muammo').replace('grammаtika','grammatika')
# Extra high-utility vocabulary. Selected for pedagogy, not a corpus ranking.
extra=[
'iltimos, salomat, tanish, tanishuv, mehmon, suhbat, gap, soʻz, ovoz, kulgi, tabassum, savol, javob, yordamchi, odamlar, hamma, hech kim, kim, nima, qanday, qayer, qachon, nega, qancha',
'bobo, buvi, farzand, qoʻshni, qarindosh, oshxona, hovli, tom, pol, devor, stol, stul, gilam, choy, non, ovqat, idish, kosа, qoshiq, piyola, sochiq, sovun, kiyim, kalit'.replace('kosа','kosa'),
'kecha, hozir, keyin, avval, tong, ertalab, tush, kechqurun, tun, kun, hafta, oy, yil, sana, soat, daqiqa, vaqt, dushanba, seshanba, chorshanba, payshanba, juma, shanba, yakshanba',
'harf, tovush, matn, gap, satr, sahifa, nuqta, vergul, lugʻat, mashq, sinf, ustoz, talaba, imlo, yozuv, qogʻoz, ruchka, rasm, mavzu, usul, fikr, maʼno, misol, qoida',
'ochish, yopish, boshlash, tugatish, tanlash, topish, soʻrash, tushunish, oʻrganish, oʻylash, eslash, unutish, yozmoq, oʻqimoq, bermoq, olmoq, sotish, sotib olish, oʻtirish, turmoq, yuborish, kutmoq, tayyorlash, tekshirish',
'bulut, yomgʻir, muz, daryo, koʻl, dengiz, qir, tepa, vodiy, dala, bogʻ, oʻrmon, yaproq, meva, urugʻ, qush, baliq, ot, qoʻy, mol, mushuk, it, bahor, yoz',
'yoʻlak, piyoda, avtobus, poyezd, samolyot, bekat, chiptа, masofa, yoʻnalish, burilish, oʻng, chap, old, orqa, yaqin, uzoq, kirish, chiqish, bino, mahalla, makon, tuman, viloyat, poytaxt'.replace('chiptа','chipta'),
'boʻlim, tashkilot, jamoa, kasb, tajriba, malaka, ishchi, mutaxassis, yigʻilish, qaror, topshiriq, ijro, nazorat, xat, ariza, roʻyxat, taklif, loyiha, maqsad, sifat, xizmat, natija, muammo, yechim',
'oq, qora, qizil, koʻk, yashil, sariq, iliq, sovuq, issiq, yumshoq, qattiq, ogʻir, yengil, keng, tor, baland, past, toʻgʻri, notoʻgʻri, shirin, achchiq, kuchli, zaif, foydali',
' tashabbuskorlik, tashkilotchilik, insonparvarlik, ijodkorlik, mustaqillik, muammolar, munosabat, majburiyat, ishonchlilik, barqarorlik, tushuncha, mulohaza, maqsadga muvofiq, tashkiliy, izchillik, aniqlik, xabardorlik, intizom, masʼuliyatli, muvaffaqiyatli, takliflar, oʻzlashtirish, rivojlantirish, hamjihatlik'.strip()]
# Transliteration for curated study text. Exceptions override ambiguous/borrowed forms.
exceptions={'sentabr':'сентябрь','oktabr':'октябрь','noyabr':'ноябрь','dekabr':'декабрь','yanvar':'январь','fevral':'февраль','aprel':'апрель','iyun':'июнь','iyul':'июль','poyezd':'поезд','foiz':'фоиз','konsepsiya':'концепция','konsepsiyasini':'концепциясини','ekspert':'эксперт','ekspertiza':'экспертиза','strategiya':'стратегия','texnik':'техник','texnologiya':'технология','sifat':'сифат','fakt':'факт','ssenariy':'сценарий','resurs':'ресурс','variant':'вариант','grammatika':'грамматика','samolyot':'самолёт','avtobus':'автобус','stul':'стул','ruchka':'ручка','loyiha':'лойиҳа','loyihasi':'лойиҳаси','loyihasini':'лойиҳасини','loyihada':'лойиҳада','loyihani':'лойиҳани','loyihalar':'лойиҳалар','dushanba':'душанба','seshanba':'сешанба','chorshanba':'чоршанба','payshanba':'пайшанба','yakshanba':'якшанба','shay':'шай','tashabbus':'ташаббус','majburiyat':'мажбурият','muvaffaqiyat':'муваффақият','maqsadga':'мақсадга','sinf':'синф','tahlil':'таҳлил','siyosat':'сиёсат','dunyо':'дунё','dunyo':'дунё','boshqa':'бошқа','xayr':'хайр','shart':'шарт','iy':'ий','reja':'режа','poytaxt':'пойтахт','obyekt':'объект','obyektni':'объектни','obyektlar':'объектлар','obyektga':'объектга','obyektning':'объектнинг','konsepsiyada':'концепцияда','konsepsiyasini':'концепциясини','konsepsiyasi':'концепцияси','ssenariy':'сценарий','ssenariylar':'сценарийлар','ekspertiza':'экспертиза','feʼl':'феъл','iyun':'июнь','yelkani':'елкани','yaʼni':'яъни'}
base=dict(zip('abdefghijklmnopqrstvuxyz','абдефгҳижклмнопқрствухйз'))
# explicit mapping avoids positional mismatch
base={'a':'а','b':'б','d':'д','e':'е','f':'ф','g':'г','h':'ҳ','i':'и','j':'ж','k':'к','l':'л','m':'м','n':'н','o':'о','p':'п','q':'қ','r':'р','s':'с','t':'т','u':'у','v':'в','x':'х','y':'й','z':'з','c':'с','ʼ':'ъ'}
def word_cyr(w):
    lw=w.lower()
    if lw in exceptions: out=exceptions[lw]
    else:
        out=''; i=0
        while i<len(lw):
            ch=lw[i]; pair=lw[i:i+2]; tri=lw[i:i+3]
            if pair in ('oʻ','gʻ','sh','ch'):
                out+=dict(oʻ='ў',gʻ='ғ',sh='ш',ch='ч')[pair];i+=2;continue
            if pair in ('ya','yo','yu','ye') and tri!='yoʻ':
                out+=dict(ya='я',yo='ё',yu='ю',ye='е')[pair];i+=2;continue
            if ch=='e' and (i==0 or lw[i-1] in 'aiouʻ'):out+='э'
            else:out+=base.get(ch,ch)
            i+=1
    if w.isupper():return out.upper()
    return out[:1].upper()+out[1:] if w[0].isupper() else out

def cyr(s):return re.sub(r'[A-Za-zʻʼ]+',lambda m:word_cyr(m.group()),s)
def new(s):return re.sub(r'Oʻ|oʻ|Gʻ|gʻ|Sh|sh|SH|Ch|ch|CH',lambda m:{'Oʻ':'Ö','oʻ':'ö','Gʻ':'Ğ','gʻ':'ğ','Sh':'Ş','sh':'ş','SH':'Ş','Ch':'Ç','ch':'ç','CH':'Ç'}[m.group()],s)
levels=[]
for line in raw.splitlines():
    if line.startswith('@'):
        n,t,ru=line[1:].split('|'); levels.append({'n':int(n),'title':t,'ru':ru,'topics':[]})
    elif line.strip():
        title,rule,words,m1,m2,task=line.split('|'); w=words.split(', ')
        if levels[-1]['n']==1:w+=extra[len(levels[-1]['topics'])].split(', ')
        w=list(dict.fromkeys(w));levels[-1]['topics'].append(dict(title=title,rule=rule,words=w,models=[m1,m2],task=task))
# Explicit orthography diagnostic pairs. Questions use a correct and plausible wrong variant.
pairs=[('hujjat','xujjat'),('xabar','habar'),('xato','hato'),('hisobot','xisobot'),('masʼuliyat','masuliyat'),('maʼlumot','malumot'),('eʼtibor','etibor'),('taʼlim','talim'),('muvaffaqiyat','muvafaqiyat'),('muammo','muamo'),('jiddiy','jidiy'),('albatta','albata'),('tashabbus','tashabus'),('qishloq','kishloq'),('oʻqituvchi','oqituvchi'),('gʻoya','goya'),('toʻgʻri','togri'),('har bir','harbir'),('hech kim','hechkim'),('bir necha','birnecha'),('tez-tez','tez tez'),('Toshkent','toshkent'),('qishloqqa','qishloqga'),('terakka','terakga'),('uch kitob','uch kitoblar'),('uchrashuv','uchrasuv'),('maʼno','mano'),('sanʼat','sanat'),('shahar','sahar'),('xulosa','hulosa')]
for i,(a,b) in enumerate(pairs):assert a!=b and cyr(a)!=cyr(b),(a,b)
# Complete alphabet blocks, script specific; not an official stroke-order model.
alphabet_l=['A a  B b  D d','E e  F f  G g','H h  I i  J j','K k  L l  M m','N n  O o  P p','Q q  R r  S s','T t  U u  V v','X x  Y y  Z z','Oʻ oʻ  Gʻ gʻ  Sh sh','Ch ch  Ng ng  ʼ']
alphabet_c=['А а  Б б  В в  Г г','Д д  Е е  Ё ё  Ж ж','З з  И и  Й й  К к','Л л  М м  Н н  О о','П п  Р р  С с  Т т','У у  Ф ф  Х х  Ц ц','Ч ч  Ш ш  Ъ ъ','Ь ь  Э э  Ю ю  Я я','Ў ў  Қ қ  Ғ ғ  Ҳ ҳ','Нг нг  Ш ш  Ч ч']
# Each 100-page book is 10 units, each in 10 spaced practice formats.
modes=[('Nazariya va namuna','Правило и образец'),('Oʻng qoʻl','Правая рука'),('Chap qoʻl','Левая рука'),('Imlo va xotira','Орфография и память'),('Soʻz birikmalari','Активная лексика'),('Gap va matn','Предложения и текст'),('Yozuvlararo mashq','Две письменности'),('Tahrir','Редактура'),('Amaliy topshiriq','Практическая работа'),('Nazorat va takror','Самоконтроль и повторение')]
# Separate scripts generated from a paired semantic bank, flagged draft for Cyrillic expert review.
for lev in levels:
    units=[]
    for j,t in enumerate(lev['topics']):
        for k in range(1 if lev['n']==1 else 2):
            units.append({**t,'model':t['models'][k],'alt':t['models'][1-k],'unit':len(units)+1,'variant':k})
    assert len(units)==10
    lev['units']=units
    del lev['topics']
# store paired banks without transliterating Russian labels
fields=['title','rule','model','alt','task']
for lev in levels:
    lev['cy_title']=cyr(lev['title'])
    for u in lev['units']:
        u['cy']={f:cyr(u[f]) for f in fields};u['cy']['words']=[cyr(w) for w in u['words']]
        u['new']={f:new(u[f]) for f in fields};u['new']['words']=[new(w) for w in u['words']]
        u['id']=f'{lev["n"]:02d}-{u["unit"]:02d}'
D={'levels':levels,'modes':[{'lot':a,'cyr':cyr(a),'ru':b} for a,b in modes], 'alphabet':{'lot':alphabet_l,'cyr':alphabet_c},'diagnostic':[{'lot':[a,b],'cyr':[cyr(a),cyr(b)]} for a,b in pairs]}
(SRC/'curriculum.json').write_text(json.dumps(D,ensure_ascii=False,separators=(',',':')))
# PDF design: A4 generous margins, high contrast, faint trace samples; no decorative clutter.
for name,file in [('N','NotoSans-Regular.ttf'),('B','NotoSans-Bold.ttf'),('I','NotoSans-Italic.ttf')]:pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/noto/'+file))
W,H=A4; M=42; R=W-M; INK='#17352E'; MUT='#51625D'; GRID='#A8B6B2'; PALE='#CBD3D1'

def txt(c,x,y,s,size=10,font='N',color=INK):
    c.setFillColor(HexColor(color)); c.setFont(font,size);c.drawString(x,H-y,s)
def wrap(c,s,x,y,width=R-M,size=11,font='N',color=INK,leading=None):
    leading=leading or size*1.5; line=''
    for w in s.split():
        test=(line+' '+w).strip()
        if pdfmetrics.stringWidth(test,font,size)>width and line:
            txt(c,x,y,line,size,font,color); y+=leading;line=w
        else:line=test
    if line:txt(c,x,y,line,size,font,color);y+=leading
    return y

def hr(c,y,color=GRID):c.setStrokeColor(HexColor(color));c.setLineWidth(.55);c.line(M,H-y,R,H-y)
def lines(c,y,n,step=26,sample=None):
    for i in range(n):
        yy=y+i*step;hr(c,yy);c.setDash(2,3);hr(c,yy-12,'#D4DCDA');c.setDash()
        if i==0 and sample:
            sz=min(21, (R-M-10)/max(pdfmetrics.stringWidth(sample,'I',1),1));txt(c,M+4,yy-3,sample,sz,'I','#A0AEAA')
    return y+n*step

def block(c,y,label,body):
    txt(c,M,y,label,9,'B',MUT);return wrap(c,body,M,y+18,size=11.5)+8

def words(c,ws,y):
    # Keep large words, wrap by measured width, max two to three lines on a page.
    return wrap(c,'  ·  '.join(ws),M,y,size=20,font='I',leading=29)+5

def page(c,lev,u,mode,script,pn):
    C=script=='cyr'; conv=cyr if C else lambda s:s; d=u['cy'] if C else u; other=u if C else u['cy']; bank=d['words']; mod=conv(modes[mode][0]);
    c.setFillColor(HexColor(INK));c.rect(0,H-7,W,7,fill=1,stroke=0)
    txt(c,M,34,'LINGUA STUDIO / OʻZBEK TILI',10,'B');txt(c,M,51,('КИРИЛЛ' if C else 'LOTIN')+f'  /  {lev["n"]:02d}  /  {u["unit"]:02d}.{mode+1:02d}',9,'N',MUT)
    c.setFont('N',9);c.setFillColor(HexColor(MUT));c.drawRightString(R,H-34,f'{pn:03d} / 100')
    y=wrap(c,d['title'],M,84,size=23,font='B',leading=28)
    y=wrap(c,mod+'  /  '+modes[mode][1],M,y+3,size=10,font='B',color=MUT)+8;hr(c,y);y+=20
    # Rotate word selection through broad foundation banks, avoid excessive tracing text.
    start=(mode*4+(u['variant']*2))%len(bank); chosen=(bank+bank)[start:start+min(6,len(bank))]
    if lev['n']==1 and mode>=5:
        y=words(c,chosen,y+7)
    if mode==0:
        y=block(c,y,conv('Qoida'),d['rule'])
        if lev['n']==1:
            y=words(c,[D['alphabet'][script][u['unit']-1]],y+7)
        y=words(c,chosen,y+7); y=block(c,y,conv('Namuna'),d['model']); y=block(c,y,conv('Mashq'),conv('Namunani oʻqing. Har bir soʻzni sekin va aniq yozing.'));lines(c,y+19,7,26,chosen[0])
    elif mode in (1,2):
        y=block(c,y,conv('Usul'),conv('Yelkani boʻsh tuting. Harflar balandligi va soʻzlar orasidagi masofani bir xil saqlang. Ogʻriq boʻlsa, mashqni toʻxtating.'))
        y=words(c,chosen,y+7);y=block(c,y,conv('Namuna'),d['model']);y=block(c,y,conv('Vazifa'),conv('Avval och rangli namunadan foydalaning, keyin mustaqil yozing. Tezlikdan oldin aniqlikni saqlang.'));lines(c,y+17,10,25,chosen[0]+'  '+chosen[1])
    elif mode==3:
        y=block(c,y,conv('Qoida'),d['rule']);y=words(c,chosen,y+7)
        y=block(c,y,conv('Vazifa'),conv('Soʻzlarni 30 soniya oʻqing. Ushbu qismni qogʻoz bilan yoping va soʻzlarni yoddan yozing. Keyin tekshiring.'));y=lines(c,y+18,7,28);y=block(c,y+5,conv('Xato tahlili'),conv('Xato soʻz, toʻgʻri shakl, sabab.'));lines(c,y+14,3,25)
    elif mode==4:
        y=block(c,y,conv('Lugʻat'),conv('Soʻzning maʼnosini tushuntiring va uni tabiiy birikmada ishlating.'));y=words(c,chosen,y+7);y=block(c,y,conv('Namuna'),d['model']);y=block(c,y,conv('Vazifa'),conv('Uchta soʻzga izoh, uchta birikma va ikkita yangi gap yozing.'));lines(c,y+18,11,25)
    elif mode==5:
        y=block(c,y,conv('Qoida'),d['rule']);y=block(c,y,conv('Namuna'),d['model']);y=block(c,y,conv('Ikkinchi namuna'),d['alt']);y=block(c,y,conv('Vazifa'),d['task']);lines(c,y+18,10 if lev['n']==1 else 12,25)
    elif mode==6:
        y=block(c,y,conv('Ikkinchi yozuv'),other['model']);y=block(c,y,conv('Vazifa'),conv('Matnni ushbu daftar yozuvida mustaqil yozing. Maxsus harflar va belgilarni tekshiring.'));y=lines(c,y+18,5 if lev['n']==1 else 6,26);y=block(c,y+5,conv('Tekshiruv'),conv('Soʻzlarni ikkinchi yozuvda qayta oʻqing. Xatolarni belgilang.'));lines(c,y+16,5 if lev['n']==1 else 6,26)
    elif mode==7:
        y=block(c,y,conv('Qoida'),d['rule']);
        if lev['n']<=3:
            pair=pairs[(u['unit']-1+(lev['n']-1)*10)%len(pairs)];y=block(c,y,conv('Xatoni toping'),conv(pair[1]));y=block(c,y,conv('Vazifa'),conv('Toʻgʻri shaklni yozing, soʻng u bilan gap tuzing. Javobni ilovada tekshiring.'))
        else:
            y=block(c,y,conv('Namuna'),d['model']);y=block(c,y,conv('Vazifa'),conv('Namunani boshqa shaklda, lekin mazmunini saqlab yozing. Qoida asosida tahrir qiling.'));y=block(c,y,conv('Qoʻshimcha'),d['task'])
        lines(c,y+18,10 if lev['n']==1 else 13,25)
    elif mode==8:
        y=block(c,y,conv('Holat'),d['model']+' '+d['alt']);y=block(c,y,conv('Amaliy ish'),d['task']);y=block(c,y,conv('Mezon'),conv('Mazmun aniq, soʻzlar oʻrinli, imlo toʻgʻri, tuzilma mantiqiy boʻlsin.'))
        if lev['n']>=15:
            outlines={15:'Kimga / kimdan; asos va maqsad; faktlar; soʻrov yoki taklif; sana va imzo.',16:'Natija; ijro holati; muammo; masʼul va muddat; zarur qaror.',17:'Savol va davr; manba; hisob-kitob; cheklov; tavsiya.',18:'Savol; usul; mezonlar; xavf; tekshiruv rejasi.',19:'Maqsad va doira; rollar; talablar; cheklov; qabul mezonlari.',20:'Qisqa xulosa; dalillar; tahlil; variantlar; tavsiya va nazorat.'}
            y=block(c,y,conv('Tuzilma'),conv(outlines[lev['n']]))
        lines(c,y+18,12 if lev['n']==1 or lev['n']>=15 else 15,25)
    else:
        y=block(c,y,conv('Mustaqil nazorat'),conv('Avvalgi sahifalarni yopib, mavzu qoidasini izohlang. Uchta soʻz va ikkita yangi gap yozing.'));y=block(c,y,conv('Yakuniy topshiriq'),d['task']);y=lines(c,y+18,8 if lev['n']==1 else 11,25);y=block(c,y+5,conv('Takror'),conv('1-kun / 3-kun / 7-kun / 14-kun: natijani belgilang.'));txt(c,M,y+12,conv('Aniqlik: ____ / 5     Yozuv: ____ / 5     Sana: __________'),10,'N')
    hr(c,788);txt(c,M,807,conv('Sana: __________   Natija: ______   Takror: 1 / 3 / 7 / 14'),9,'N',MUT);txt(c,M,824,('Учебный материал · наклонный печатный образец · '+('кирилл.' if C else 'lotin 1995')),8,'N',MUT)
    c.showPage()

if __name__=='__main__':
    for script in ['lot','cyr']:
        for lev in levels:
            path=OUT/f'UZ-{script.upper()}-Level-{lev["n"]:02d}-100p.pdf'; c=canvas.Canvas(str(path),pagesize=A4,pageCompression=1);c.setTitle(f'Lingua Studio 6 | {script} | {lev["n"]:02d} | {lev["ru"]}')
            for u in lev['units']:
                for mode in range(10):page(c,lev,u,mode,script,(u['unit']-1)*10+mode+1)
            c.save()
    print('books:',len(list(OUT.glob('*.pdf'))),'levels:',len(levels),'units:',sum(len(l['units']) for l in levels),'foundation vocabulary:',len(set(w for u in levels[0]['units'] for w in u['words'])))
