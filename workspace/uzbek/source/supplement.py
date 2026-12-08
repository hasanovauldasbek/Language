from build import *
# Original worked examples; all cases and numbers are fictional.
examples=[
('Tahliliy hisobot',[
('Mavzu','Arizalarni oʻz vaqtida koʻrib chiqish holati (shartli oʻquv misoli).'),
('Maqsad','Ikki davr natijasini taqqoslash va keyingi ish boʻyicha taklif tayyorlash.'),
('Maʼlumot','Birinchi davrda 60 ta arizadan 48 tasi, ikkinchi davrda 60 ta arizadan 54 tasi oʻz vaqtida koʻrib chiqilgan.'),
('Tahlil','Bajarilish ulushi birinchi davrda 48 / 60 × 100 = 80 foiz, ikkinchi davrda 54 / 60 × 100 = 90 foiz. Oʻsish 10 foiz bandini tashkil etdi. Oʻz vaqtida koʻrib chiqilgan arizalar soni 6 taga oshdi.'),
('Cheklov','Faqat ikki davr maʼlumoti mavjud. Arizalarning murakkabligi, ish yuklamasi va oʻzgarish sabablari oʻrganilmagan. Oʻsishni muayyan choraga bogʻlash uchun qoʻshimcha dalil kerak.'),
('Taklif','Keyingi davrda arizalar turi va koʻrib chiqish muddatini qayd etish. Har hafta kechikish sabablarini tahlil qilish va yakunda natijani qayta baholash.'),
('Mustaqil mashq','Uchinchi davrda 80 ta arizadan 68 tasi vaqtida koʻrib chiqildi. Natijani hisoblang, ikkinchi davr bilan qiyoslang va yangi xulosa yozing. Javob: 85 foiz, ikkinchi davrdan 5 foiz bandi past.')]),
('Rahbar uchun qisqa maʼlumotnoma',[
('Mavzu','Topshiriqlar ijrosi toʻgʻrisida (shartli maʼlumot).'),
('Holat','Jami 40 ta topshiriqdan 30 tasi bajarilgan, 6 tasi jarayonda, 4 tasining muddati oʻtgan.'),
('Asosiy natija','Bajarilgan topshiriqlar ulushi 75 foiz. Muddati oʻtgan topshiriqlar ulushi 10 foiz.'),
('Muammo','Kechikkan 4 ta topshiriq boʻyicha sabablar va yangi muddatlar hali aniqlashtirilmagan.'),
('Taklif','Masʼul boʻlim kechikish sabablarini aniqlasin va har bir topshiriq boʻyicha yangi muddat taklif qilsin. Natija keyingi yigʻilishda koʻrib chiqilsin.'),
('Nazorat','Masʼul: topshiriqlar ijrosini nazorat qiluvchi boʻlim. Muddat: keyingi yigʻilishgacha. Tekshiruv: toʻrtta topshiriqning sababi va rejasi roʻyxatda qayd etilgan boʻlishi kerak.'),
('Mustaqil mashq','Holatni 60 soʻzdan oshirmasdan qayta yozing. Har bir raqamni saqlang va qaror talab qilinadigan masalani ajrating.')]),
('Texnik topshiriq: ijro nazorati tizimi',[
('Maqsad','Topshiriqlarni yagona roʻyxatda qayd etish va muddat holatini kuzatish.'),
('Doira','Roʻyxatga olish, masʼulni belgilash, holatni yangilash, kechikkan topshiriqlar roʻyxatini koʻrsatish. Tashqi tizimlar bilan bogʻlanish ushbu oʻquv loyihasiga kirmaydi.'),
('Rollar','Rahbar barcha topshiriqlarni koʻradi. Masʼul xodim faqat oʻziga biriktirilgan topshiriq holatini yangilaydi.'),
('Talab 1','Yangi topshiriq saqlanganda tizim unga yagona raqam beradi. Masʼul va muddat majburiy maydon boʻladi.'),
('Talab 2','Muddat oʻtgan va bajarilmagan topshiriq alohida roʻyxatda koʻrsatiladi.'),
('Talab 3','Tizim holat oʻzgarishini sana, vaqt va foydalanuvchi bilan qayd etadi.'),
('Qabul mezonlari','1. Majburiy maydon boʻsh: saqlash rad etiladi. 2. Toʻliq yozuv: yagona raqam koʻrsatiladi. 3. Muddati oʻtgan ochiq vazifa: kechikkanlar roʻyxatida koʻrinadi. 4. Begona masʼul vazifasi: tahrirlash rad etiladi. 5. Holat yangilandi: jurnalga yozuv qoʻshildi.'),
('Mustaqil mashq','Xabarnoma va qidiruv uchun ikkita talab hamda har biriga qabul mezoni yozing.')]),
('Loyiha konsepsiyasi',[
('Muammo','Rahbar topshiriqlari bir necha roʻyxatda yuritiladi. Bu ijro holatini tez aniqlashni qiyinlashtiradi.'),
('Auditoriya','Rahbar, yordamchi, ijrochi va nazorat boʻlimi.'),
('Yechim','Yagona raqamli roʻyxat, masʼul va muddat, holat kuzatuvi hamda rahbar uchun qisqa axborot.'),
('Sinov rejasi','Avval bitta boʻlimda mavjud jarayon oʻlchanadi. Keyin yangi usul kichik guruhda sinovdan oʻtkaziladi. Soʻng natijalar bir xil mezonlar asosida qiyoslanadi.'),
('Mezonlar','Topshiriqni topishga sarflangan vaqt; muddati oʻtgan topshiriqlar ulushi; notoʻgʻri yoki takroriy yozuvlar soni. Har biri sinovdan oldin va keyin oʻlchanadi.'),
('Xavflar','Maʼlumot yetishmasligi, takroriy yozuvlar va foydalanuvchi xatolari. Choralar: majburiy maydonlar, tekshiruv va qisqa oʻquv qoʻllanma.'),
('Qaror','Sinov natijalariga koʻra kengaytirish, qayta ishlash yoki toʻxtatish taklif etiladi.'),
('Mustaqil mashq','Konsepsiyani uchta aniq bosqichga ajrating. Har bir bosqich uchun masʼul, muddat va natija mezonini yozing.')])]
for script in ['lot','cyr']:
 C=script=='cyr';conv=cyr if C else lambda x:x
 path=ROOT/f'UZ-{script.upper()}-Professional-Models-and-Keys.pdf';c=canvas.Canvas(str(path),pagesize=A4,pageCompression=1)
 for i,(title,sections) in enumerate(examples,1):
  txt(c,M,33,'LINGUA STUDIO / PROFESSIONAL LAB',10,'B');txt(c,M,52,'УЧЕБНЫЕ ПРИМЕРЫ / НЕ ОФИЦИАЛЬНЫЕ БЛАНКИ',9,'N',MUT);y=wrap(c,conv(title),M,82,size=22,font='B',leading=27)+10;hr(c,y);y+=20
  for a,b in sections:y=block(c,y,conv(a),conv(b))
  assert y<789,(title,y);hr(c,788);txt(c,M,807,f'{i:02d} / 06',9,'B',MUT);c.showPage()
 for pg in range(2):
  txt(c,M,33,'LINGUA STUDIO / IMLO KALITI',10,'B');y=wrap(c,conv('Imlo mashqlari: javoblar'),M,82,size=22,font='B')+10;hr(c,y);y+=24
  txt(c,M,y,'Уровень / страница',9,'B',MUT);txt(c,M+135,y,'Ошибка',9,'B',MUT);txt(c,M+330,y,'Ответ',9,'B',MUT);y+=20
  for i,(a,b) in enumerate(pairs[pg*15:pg*15+15],pg*15):
   txt(c,M,y,f'{i//10+1:02d} / {(i%10)*10+8:03d}',10);txt(c,M+135,y,conv(b),12);txt(c,M+330,y,conv(a),12,'B');hr(c,y+8);y+=35
  txt(c,M,807,f'{pg+5:02d} / 06',9,'B',MUT);c.showPage()
 c.save()
print('supplement ready')
