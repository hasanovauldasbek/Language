import json
from pathlib import Path
cats=['Грамотность','Лексика','Мышление','Аргументация','Деловое письмо','Аналитика','Technical Writing']
raw={
'ru':'''Выберите нормативное написание.|впоследствии|в последствии|впоследствие|Наречие «впоследствии» пишется слитно и оканчивается на -ии.
Вставьте слово: «Благодаря ___ отдела проект завершён».|поддержке|поддержки|поддержкой|Предлог «благодаря» требует дательного падежа.
Выберите нормативное сочетание.|предоставить информацию|представить доступ|оказать решение|Информацию предоставляют; решение принимают.
Чем точнее заменить «делать анализ»?|анализировать|реализовывать|согласовывать|Анализировать — исследовать состав, связи и закономерности.
Какое описание проблемы конкретно?|Три отдела повторно вводят одни и те же данные.|Работу нужно улучшить.|Необходимо повысить качество системы.|Конкретная проблема описывает наблюдаемое положение дел.
Какое предложение формулирует проверяемую цель?|Сократить время регистрации заявки с 10 до 5 минут.|Обеспечить хороший сервис.|Стать самым эффективным отделом.|Проверяемая цель содержит показатель и целевое значение.
Что является аргументом в пользу электронного журнала?|Пилот показал сокращение повторного ввода данных.|Мне нравится электронный журнал.|Все должны пользоваться журналом.|Результат пилота может служить доказательством.
Какой вывод допустим: в пилоте 8 из 10 сотрудников выбрали новый интерфейс?|В пилоте большинство предпочло новый интерфейс.|Все сотрудники страны предпочитают новый интерфейс.|Новый интерфейс объективно лучше во всём.|Вывод ограничен выборкой и измеренным предпочтением.
Какая просьба руководителю наиболее конкретна?|Просим согласовать проект графика до 15 декабря.|Просим решить вопрос в ближайшее время.|Просим рассмотреть всё необходимое.|Действие, объект и срок делают запрос ясным.
Какой фрагмент уместен в нейтральном отчёте о задержке?|Поставка задержана на два дня; причина уточняется.|Поставщик опять всё испортил.|Всё ужасно, нужно срочно вмешаться.|Нейтральный стиль отделяет факт от оценки и неизвестных причин.
Из 50 заявок 40 обработаны вовремя. Какова доля?|80%|20%|90%|40 / 50 = 0,8, то есть 80%.
В январе было 20 жалоб, в феврале 15. Какой вывод верен?|Число жалоб уменьшилось на 5, или на 25%.|Число жалоб уменьшилось на 5%.|Качество обслуживания выросло на 25%.|Изменение числа жалоб не доказывает изменение качества в том же размере.
Какое требование можно проверить тестом?|После сохранения заявки система показывает её уникальный номер.|Система должна быть современной.|Пользователю должно быть приятно работать.|Наблюдаемый результат можно проверить.
Какой пункт описывает исключение?|Если файл больше 10 МБ, загрузка отклоняется с сообщением.|Загружать файлы удобно.|Интерфейс должен быть качественным.|Исключение задаёт условие и ожидаемое поведение.''',
'en':'''Choose the correct sentence.|The report was submitted yesterday.|The report has submit yesterday.|The report were submitted yesterday.|Use was with the singular subject and the past participle.
Choose the correct phrase.|We are interested in the results.|We are interested on the results.|We are interested at the results.|Interested takes the preposition in.
Choose the natural collocation.|meet a deadline|do a deadline|make a deadline|Meet a deadline means complete work by the specified time.
Choose the precise verb: The analyst ___ the two options.|compared|did|made|Compare expresses the action of examining similarities and differences.
Which statement describes an observable problem?|Staff enter the same data in two systems.|The system should be better.|We need innovation.|An observable problem describes what happens now.
Which goal is measurable?|Reduce approval time from four days to two.|Improve everything quickly.|Make the service excellent.|A measurable goal has a metric and a target.
Which statement supports the claim with evidence?|A pilot reduced duplicate entries from 30 to 10 per week.|I like the new system.|Everyone should support the new system.|A measured pilot result can support a claim.
Eight of ten pilot users chose option A. What follows?|Most pilot users preferred option A.|All users everywhere prefer A.|A is better in every respect.|Limit the conclusion to the measured sample.
Which request specifies action and deadline?|Please approve the draft schedule by Friday.|Please deal with this soon.|Please consider the matter as appropriate.|The action, object and deadline are explicit.
Which sentence is neutral and factual?|Delivery is two days late; the cause is under investigation.|The supplier has ruined everything again.|This situation is completely unacceptable.|A factual report separates observed facts from judgment.
40 of 50 requests were processed on time. What proportion?|80%|20%|90%|Divide 40 by 50 and multiply by 100.
Complaints fell from 20 to 15. Which statement is supported?|The number fell by 25%.|The number fell by 5%.|Service quality rose by 25%.|The relative change is 5 divided by 20; causation is not established.
Which requirement is testable?|After saving, the system displays a unique request ID.|The system must be modern.|The interface must feel amazing.|The observable result can be verified.
Which statement specifies an exception?|If the file exceeds 10 MB, reject it and display an error.|File uploads should be easy.|The screen should look professional.|An exception specifies a condition and expected response.''',
'uz':'''To‘g‘ri yozilgan so‘zni tanlang.|e’tibor|etibor|e’tiborr|E’tibor so‘zida tutuq belgisi bor.
To‘g‘ri shaklni tanlang: «Hisobot ___ tayyorlandi».|talabga muvofiq|talabni muvofiq|talabdan muvofiq|Muvofiq ko‘makchisi jo‘nalish kelishigi bilan ishlatiladi.
Mos birikmani tanlang.|muddatga rioya qilish|muddatni rioya qilish|muddatdan rioya qilish|Rioya qilish jo‘nalish kelishigini talab qiladi.
Aniq fe’lni tanlang: «Mutaxassis ikki variantni ___».|taqqosladi|qildi|bo‘ldi|Taqqoslash o‘xshash va farqli jihatlarni aniqlashdir.
Qaysi gap muammoni aniq ifodalaydi?|Xodimlar bir xil ma’lumotni ikki tizimga kiritadi.|Tizim yaxshi bo‘lishi kerak.|Ishni yaxshilash zarur.|Aniq muammo kuzatiladigan holatni ifodalaydi.
Qaysi maqsadni o‘lchash mumkin?|Arizani ko‘rib chiqish vaqtini 4 kundan 2 kunga qisqartirish.|Xizmatni yaxshilash.|Eng yaxshi bo‘lim bo‘lish.|Maqsadda ko‘rsatkich va kutilgan natija bor.
Qaysi gap dalil keltiradi?|Sinovda takroriy yozuvlar haftasiga 30 tadan 10 taga kamaydi.|Menga tizim yoqadi.|Hamma tizimdan foydalanishi kerak.|Sinov natijasi fikrni asoslashga xizmat qiladi.
Sinovda 10 xodimdan 8 nafari A variantini tanladi. To‘g‘ri xulosa?|Sinov ishtirokchilarining aksariyati A variantini tanladi.|Barcha xodimlar A variantini tanlaydi.|A varianti har jihatdan eng yaxshi.|Xulosa sinov doirasi bilan cheklanishi kerak.
Qaysi murojaat aniq?|Jadval loyihasini juma kunigacha tasdiqlashingizni so‘raymiz.|Masalani tezroq hal qilishingizni so‘raymiz.|Barcha masalalarni ko‘rib chiqing.|Harakat, obyekt va muddat ko‘rsatilgan.
Qaysi gap xolis?|Yetkazib berish ikki kunga kechikdi, sababi aniqlanmoqda.|Yetkazib beruvchi hamma ishni buzdi.|Vaziyat juda yomon.|Xolis matn faktni bahodan ajratadi.
50 ta arizadan 40 tasi o‘z vaqtida ko‘rib chiqildi. Ulushi qancha?|80%|20%|90%|40 ni 50 ga bo‘lib, 100 ga ko‘paytiramiz.
Shikoyatlar soni 20 tadan 15 taga tushdi. Xulosa?|Shikoyatlar soni 25% ga kamaydi.|Shikoyatlar soni 5% ga kamaydi.|Xizmat sifati 25% ga oshdi.|5 / 20 = 25%; xizmat sifati alohida o‘lchanadi.
Qaysi talabni tekshirish mumkin?|Ariza saqlangach, tizim uning noyob raqamini ko‘rsatadi.|Tizim zamonaviy bo‘lishi kerak.|Interfeys juda qulay bo‘lishi kerak.|Natijani kuzatish va tekshirish mumkin.
Qaysi gap istisno holatini belgilaydi?|Fayl 10 MB dan katta bo‘lsa, tizim yuklashni rad etadi va xabar chiqaradi.|Fayl yuklash qulay bo‘lishi kerak.|Interfeys chiroyli bo‘lishi kerak.|Shart va tizimning javobi aniq.''',
'uzc':'''Тўғри ёзилган сўзни танланг.|эътибор|этибор|эътиборр|Эътибор сўзида ъ белгиси ёзилади.
Тўғри шаклни танланг: «Ҳисобот ___ тайёрланди».|талабга мувофиқ|талабни мувофиқ|талабдан мувофиқ|Мувофиқ кўмакчиси жўналиш келишиги билан ишлатилади.
Мос бирикмани танланг.|муддатга риоя қилиш|муддатни риоя қилиш|муддатдан риоя қилиш|Риоя қилиш жўналиш келишигини талаб қилади.
Аниқ феълни танланг: «Мутахассис икки вариантни ___».|таққослади|қилди|бўлди|Таққослаш ўхшаш ва фарқли жиҳатларни аниқлашдир.
Қайси гап муаммони аниқ ифодалайди?|Ходимлар бир хил маълумотни икки тизимга киритади.|Тизим яхши бўлиши керак.|Ишни яхшилаш зарур.|Аниқ муаммо кузатиладиган ҳолатни ифодалайди.
Қайси мақсадни ўлчаш мумкин?|Аризани кўриб чиқиш вақтини 4 кундан 2 кунга қисқартириш.|Хизматни яхшилаш.|Энг яхши бўлим бўлиш.|Мақсадда кўрсаткич ва кутилган натижа бор.
Қайси гап далил келтиради?|Синовда такрорий ёзувлар ҳафтасига 30 тадан 10 тага камайди.|Менга тизим ёқади.|Ҳамма тизимдан фойдаланиши керак.|Синов натижаси фикрни асослашга хизмат қилади.
Синовда 10 ходимдан 8 нафари А вариантини танлади. Тўғри хулоса?|Синов иштирокчиларининг аксарияти А вариантини танлади.|Барча ходимлар А вариантини танлайди.|А варианти ҳар жиҳатдан энг яхши.|Хулоса синов доираси билан чекланиши керак.
Қайси мурожаат аниқ?|Жадвал лойиҳасини жума кунигача тасдиқлашингизни сўраймиз.|Масалани тезроқ ҳал қилишингизни сўраймиз.|Барча масалаларни кўриб чиқинг.|Ҳаракат, объект ва муддат кўрсатилган.
Қайси гап холис?|Етказиб бериш икки кунга кечикди, сабаби аниқланмоқда.|Етказиб берувчи ҳамма ишни бузди.|Вазият жуда ёмон.|Холис матн фактни баҳолашдан ажратади.
50 та аризадан 40 таси ўз вақтида кўриб чиқилди. Улуши қанча?|80%|20%|90%|40 ни 50 га бўлиб, 100 га кўпайтирамиз.
Шикоятлар сони 20 тадан 15 тага тушди. Хулоса?|Шикоятлар сони 25% га камайди.|Шикоятлар сони 5% га камайди.|Хизмат сифати 25% га ошди.|5 / 20 = 25%; хизмат сифати алоҳида ўлчанади.
Қайси талабни текшириш мумкин?|Ариза сақлангач, тизим унинг ноёб рақамини кўрсатади.|Тизим замонавий бўлиши керак.|Интерфейс жуда қулай бўлиши керак.|Натижани кузатиш ва текшириш мумкин.
Қайси гап истисно ҳолатини белгилайди?|Файл 10 MB дан катта бўлса, тизим юклашни рад этади ва хабар чиқаради.|Файл юклаш қулай бўлиши керак.|Интерфейс чиройли бўлиши керак.|Шарт ва тизимнинг жавоби аниқ.'''}
D={}
for lang,txt in raw.items():
 D[lang]=[]
 for i,line in enumerate(txt.splitlines()):
  q,a,b,c,why=line.split('|'); opts=[a,b,c]; shift=(i*2+1)%3; opts=opts[shift:]+opts[:shift];D[lang].append(dict(cat=cats[i//2],q=q,options=opts,a=opts.index(a),why=why))
assert all(len(v)==14 for v in D.values())
Path(__file__).with_name('diagnostic.json').write_text(json.dumps(D,ensure_ascii=False,indent=2))
