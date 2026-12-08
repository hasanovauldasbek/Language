import re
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
