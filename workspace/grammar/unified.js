'use strict';
const $=id=>document.getElementById(id),cat=JSON.parse($('catalog').textContent),modules=JSON.parse($('modules').textContent),all=[...cat.courses,...cat.labs],byId=Object.fromEntries(all.map(c=>[c.id,c])),byKey=Object.fromEntries(all.map(c=>[c.key,c]));
const legacyKey = 'lingua.grandgrammar.unified.2410.v1';
const K = 'lingua.grandgrammar.unified.2410.active.v1';
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));const obj=x=>x!==null&&typeof x==='object'&&!Array.isArray(x),int=(n,a,b)=>Number.isSafeInteger(n)&&n>=a&&n<=b,rec=r=>obj(r)&&typeof r.first==='boolean'&&typeof r.last==='boolean'&&int(r.attempts,1,1000000);const assert=(x,m)=>{if(!x)throw Error(m)};
const fresh=()=>({schema:1,product:'grand-grammar-unified-2410',profiles:{},exam:{variant:0,answers:{},submitted:false,date:null}});let state=fresh(),view='Обзор',examPart=0,graphPart='01',search='';
const examItems=v=>cat.courses.flatMap(c=>c.units.map(u=>({...u.exam[v],part:c.id,unit:u.n,key:c.id+':'+u.n,title:u.title})));const norm=s=>String(s).toLowerCase().replace(/[’‘]/g,"'").replace(/\s+/g,' ').trim().replace(/[.!?]$/,'').trim().replace(/\bdoesn't\b/g,'does not').replace(/\bdon't\b/g,'do not').replace(/\bisn't\b/g,'is not').replace(/\baren't\b/g,'are not');
const alternativeExamAnswers = {'01:u10-25': ['Because I am tired, I rest.']};
const currentGradingVersion = 2;

function legacyMatch(s,q){if(q.q.includes('capitalization')||q.q==='where is the office.'||q.q.includes('разделите точкой')||/^[.!?]$/.test(q.a))return s.trim().replace(/[’‘]/g,"'").replace(/\s+/g,' ')===q.a.trim().replace(/[’‘]/g,"'");if(q.a==='—')return ['—','-','zero','no article'].includes(s.trim().toLowerCase());return norm(s)===norm(q.a)}

function match(answer, question) {
    const value = String(answer ?? '').trim();
    if (!value) return false;
    const expected = question.a.trim();
    if (/^[.!?,;:]+$/.test(expected)) return value === expected;
    if (expected.endsWith('?') !== value.endsWith('?')) return false;
    const alternatives = alternativeExamAnswers[question.part + ':' + question.id] || [];
    return legacyMatch(value, question) || alternatives.some(candidate => norm(value) === norm(candidate));
}

function examAnswerIsCorrect(exam, question) {
    const answer = exam.answers[question.key] || '';
    return exam.submitted && exam.gradingVersion === undefined
        ? legacyMatch(answer, question)
        : match(answer, question);
}
function validateProfile(c,p){assert(obj(p),'Неверный профиль '+c.id);if(c.units){assert(p.version===1&&(c.id==='01'?p.part===undefined||p.part==='01':p.part===c.id)&&obj(p.records)&&obj(p.drafts),'Несовместимый формат '+c.id);const ids=new Set(c.units.flatMap(u=>u.practice));for(const [id,r] of Object.entries(p.records))assert(ids.has(id)&&rec(r)&&int(r.streak,0,5)&&Number.isFinite(r.due),'Некорректная запись '+c.id+':'+id);for(const [id,d] of Object.entries(p.drafts))assert(/^(10|[1-9])-(speech|writing|feynman)$/.test(id)&&obj(d)&&['first','second','explain'].every(k=>typeof d[k]==='string'&&d[k].length<=20000)&&Array.isArray(d.check)&&d.check.every(i=>int(i,0,3)),'Некорректный черновик '+c.id);assert(p.exam===null||obj(p.exam)&&Array.isArray(p.exam.per)&&p.exam.per.length===10&&p.exam.per.every(x=>int(x,0,3))&&Number.isFinite(p.exam.date)&&p.exam.total===p.exam.per.reduce((a,b)=>a+b,0),'Некорректный экзамен '+c.id);if(c.id==='01'){p={...p};delete p.part}return p}if(c.kind==='construction'||c.kind==='tense'){for(const [id,r] of Object.entries(p)){const valid=c.kind==='tense'?/^(?:[0-9]|1[01])$/.test(id):/^(?:v(?:[0-9]|[1-3][0-9]|4[0-7])|[mq](?:[0-9]|1[01]))$/.test(id);assert(valid&&rec(r),'Некорректная запись '+c.id)}return p}assert(p.schema===1&&p.course===c.kind&&obj(p.records),'Несовместимая лаборатория '+c.id);for(const [id,r] of Object.entries(p.records)){if(c.id==='capstone')assert(/^[0-2]$/.test(id)&&obj(r)&&['draft','revision','notes'].every(f=>typeof r[f]==='string'&&r[f].length<=100000)&&Array.isArray(r.checks)&&r.checks.length===4&&r.checks.every(x=>typeof x==='boolean'),'Некорректная письменная работа');else assert(/^(?:[0-9]|[12][0-9])$/.test(id)&&rec(r),'Некорректная запись '+c.id)}return p}
function validate(s){assert(obj(s)&&s.schema===1&&s.product==='grand-grammar-unified-2410'&&obj(s.profiles),'Это не резервная копия Unified Academy 2.4.10');let out=fresh();for(const [id,p] of Object.entries(s.profiles)){assert(Object.hasOwn(byId,id),'Неизвестный раздел '+id);out.profiles[id]=validateProfile(byId[id],p)}let e=s.exam;assert(obj(e)&&int(e.variant,0,2)&&obj(e.answers)&&typeof e.submitted==='boolean'&&(e.date===null||Number.isFinite(e.date)),'Некорректный общий экзамен');assert(e.gradingVersion===undefined||e.submitted&&e.gradingVersion===currentGradingVersion,'Неизвестная версия проверки экзамена');assert(e.attemptId===undefined||typeof e.attemptId==='string'&&e.attemptId.length>0&&e.attemptId.length<=100,'Некорректный идентификатор попытки');let ids=new Set(examItems(e.variant).map(q=>q.key));for(const [id,a] of Object.entries(e.answers))assert(ids.has(id)&&typeof a==='string'&&a.length<=2000,'Некорректный ответ экзамена');assert(!e.submitted||Object.values(e.answers).filter(a=>a.trim()).length===250,'Незавершённый экзамен не может быть оценён');out.exam=e;return out}
const damagedMessage = 'Сохранённый профиль не читается. Восстановите полный профиль из резервной копии.';
const memoryMessage = 'Профиль в памяти · экспортируйте до закрытия';
const conflictMessage = 'Данные изменились в другой вкладке. Сохраните свою копию и откройте раздел заново.';
// The visible state may include queued edits. The committed snapshot tracks the accepted profile.
let committed = state;
let damaged = false;
let memoryOnly = !navigator.locks;
let pending = Promise.resolve();
let pendingCount = 0;
let frameSession = null;
let nextFrameId = 0;

function status() {
    $('storageStatus').textContent = damaged ? damagedMessage
        : memoryOnly ? memoryMessage
        : pendingCount ? 'Сохраняем прогресс…' : 'Единый локальный профиль · сохранение доступно';
}

function notice(message, recovery) {
    const target = $('notice');
    target.textContent = message;
    if (recovery) {
        const button = document.createElement('button');
        button.textContent = recovery.label;
        button.onclick = () => downloadFile(recovery.name, recovery.contents, recovery.type);
        target.append(' ', button);
    }
}

function fromStorage() {
    try {
        const active = localStorage.getItem(K);
        const raw = active ?? localStorage.getItem(legacyKey);
        return {raw, legacy: active === null && raw !== null};
    } catch {
        memoryOnly = true;
        return {raw: null, legacy: false};
    }
}

function decodeStored(raw) {
    try {
        const profile = raw === null ? fresh() : validate(JSON.parse(raw));
        damaged = false;
        return profile;
    } catch {
        damaged = true;
        throw Error(damagedMessage);
    }
}

function readCurrentProfile() {
    if (memoryOnly) return committed;
    const {raw} = fromStorage();
    return memoryOnly ? committed : decodeStored(raw);
}

function refreshProgress() {
    if (pendingCount) return;
    try {
        state = committed = readCurrentProfile();
    } catch (error) {
        notice(error.message);
    }
    status();
}

function commitProfile(profile, allowMemory = true) {
    if (!memoryOnly) {
        try {
            localStorage.setItem(K, JSON.stringify(profile));
        } catch {
            if (!allowMemory) throw Error('Браузер не сохранил копию. Прежний профиль доступен для восстановления.');
            memoryOnly = true;
        }
    }
    committed = profile;
    damaged = false;
}

function queueWrite(action, {recovery, onError, prefix = ''} = {}) {
    pendingCount++;
    status();
    const result = pending.then(() => memoryOnly ? action() : navigator.locks.request(K, action))
        .then(() => true, error => {
            const message = prefix + error.message;
            notice(message, recovery);
            onError?.(message);
            return false;
        }).finally(() => {
            pendingCount--;
            if (pendingCount === 0) {
                state = committed;
                updateExamCount();
            }
            status();
        });
    pending = result;
    return result;
}

function changeProgress(change, options) {
    return queueWrite(() => {
        committed = readCurrentProfile();
        const next = change(committed);
        if (next !== committed) commitProfile(next);
    }, options);
}

function initializeProgress() {
    const {raw, legacy} = fromStorage();
    try {
        const original = decodeStored(raw);
        state = committed = original;
        if (legacy && !memoryOnly) {
            queueWrite(() => {
                const current = fromStorage();
                if (current.legacy || current.raw === null) commitProfile(original);
                else committed = decodeStored(current.raw);
            });
        }
    } catch (error) {
        notice(error.message);
    }
    status();
}

const same = (one, other) => JSON.stringify(one) === JSON.stringify(other);
const withModule = (profile, id, module) => ({...profile, profiles: {...profile.profiles, [id]: module}});

function editSession(id, key, token) {
    assert(byId[id]?.key === key && frameSession?.id === id && frameSession.token === token, 'Недоступный профиль модуля');
    return frameSession;
}

window.bridgeGet = (id, key, token) => {
    const session = editSession(id, key, token);
    return session.value === null ? null : JSON.stringify(session.value);
};

window.bridgeSet = (id, key, value, token) => {
    const session = editSession(id, key, token);
    const updated = validateProfile(byId[id], JSON.parse(value));
    const expected = session.value;
    session.value = updated;
    state = withModule(state, id, updated);
    changeProgress(profile => {
        const current = profile.profiles[id] ?? null;
        assert(same(current, expected) || same(current, updated), conflictMessage);
        return withModule(profile, id, updated);
    }, {
        recovery: {
            label: 'Скачать несохранённый профиль модуля', name: 'grand-grammar-' + id + '-unsaved.json',
            type: 'application/json', contents: JSON.stringify(updated, null, 2),
        },
        onError: message => {
            if (frameSession === session) {
                const status = $('moduleFrame')?.contentDocument?.getElementById('status');
                if (status) status.textContent = message;
            }
        },
    });
};

function records(c){let p=state.profiles[c.id];return !p?{}:c.units||(!['tense','construction'].includes(c.id))?p.records:p}
function stats(c,u){let ids=u?u.practice:c.units.flatMap(x=>x.practice),rs=ids.map(id=>records(c)[id]).filter(Boolean);return {seen:rs.length,total:ids.length,first:rs.filter(x=>x.first).length,right:rs.filter(x=>x.last).length,due:rs.filter(x=>x.due<=Date.now()).length,wrong:rs.filter(x=>!x.last).length,attempts:rs.reduce((s,x)=>s+x.attempts,0)}}
function total(){let t={seen:0,total:0,first:0,right:0,due:0,wrong:0,attempts:0};cat.courses.forEach(c=>{let s=stats(c);for(const k in t)t[k]+=s[k]});return t}function pct(n,d){return d?Math.round(n/d*100)+'%':'—'}function bar(n,d){return `<div class="bar"><span style="width:${d?Math.max(0,Math.min(100,n/d*100)):0}%"></span></div>`}function tile(label,value,desc){return `<div class="tile"><div class="label">${esc(label)}</div><div class="big">${esc(value)}</div><div class="muted">${esc(desc)}</div></div>`}
function passed(c){let e=state.profiles[c.id]?.exam;return !!e&&e.total>=24&&e.per.every(x=>x>=2)}function route(){let units=cat.courses.flatMap(c=>c.units.map(u=>({c,u,s:stats(c,u)})));return units.filter(x=>x.s.due||x.s.seen<x.s.total||x.s.wrong).sort((a,b)=>{let score=x=>x.s.wrong*100+x.s.due*10+(x.s.total-x.s.seen)/x.s.total+(x.c.prereq.every(p=>passed(byId[p]))?2:0);return score(b)-score(a)||Number(a.c.id)-Number(b.c.id)||a.u.n-b.u.n}).slice(0,8)}
const pages=['Обзор','Академии','Маршрут','Карта знаний','Аналитика','Общий экзамен','Лаборатории','Резервная копия'];function nav(){ $('nav').innerHTML=pages.map(p=>`<button data-page="${p}" aria-current="${view===p}">${p}</button>`).join('');$('nav').querySelectorAll('button').forEach(b=>b.onclick=()=>go(b.dataset.page))}function go(p){refreshProgress();view=p;frameSession=null;render()}
function routeHTML(){let a=route();return a.length?a.map(x=>`<div class="lessonrow"><span><b>${x.c.id}.${x.u.n} · ${esc(x.u.title)}</b><br><small class="muted">${x.s.wrong} ошибок · ${x.s.due} к повторению · ${x.s.seen}/${x.s.total} выполнено${x.c.prereq.every(p=>passed(byId[p]))?'':' · рекомендованы предварительные части'}</small></span><button data-unit="${x.c.id}:${x.u.n}">Урок</button>${x.s.due?`<button data-review="${x.c.id}">Повторение</button>`:''}</div>`).join(''):'<p>На данный момент нет незавершённых или просроченных заданий.</p>'}
function overview(){let t=total();return `<section class="panel"><div class="label">MASTER PROGRAMME / 25 OF 25</div><h2>Единый учебный кабинет</h2><p>Все курсы и лаборатории открываются внутри кабинета. Учебный прогресс сохраняется в едином профиле. Перед сменой модуля сохраните незавершённые письменные работы кнопкой внутри урока.</p><div class="grid">${tile('Практика',t.seen+' / 5750','Выполнено хотя бы один раз')}${tile('Первая попытка',pct(t.first,t.seen),'Точность без повторных попыток')}${tile('К повторению',t.due,'Просроченные упражнения')}${tile('Зачтено курсов',cat.courses.filter(passed).length+' / 25','Экзамен 24/30 и минимум 2/3 по теме')}</div>${bar(t.seen,5750)}</section><section class="panel"><h2>Рекомендованный маршрут</h2>${routeHTML()}</section><section class="panel"><h2>Полная программа</h2><div class="grid">${tile('Основные страницы','2500','25 учебных томов')}${tile('Ответы','500','25 книг ключей')}${tile('Контроль','750','Встроенные контрольные вопросы')}${tile('Лаборатории','6','174 проверяемых задания и 3 письменных кейса')}</div></section>`}
function academyCard(c){let s=stats(c);return `<div class="tile"><div class="label">PART ${c.id}</div><h3>${esc(c.title)}</h3><p class="muted">${s.seen}/230 · ${s.due} к повторению · ${passed(c)?'Зачтено':'Не зачтено'}</p>${bar(s.seen,230)}<div class="row"><button class="primary" data-open="${c.id}">Открыть</button><a class="btn small" href="${esc(c.pdf)}" target="_blank">PDF</a><a class="btn small" href="${esc(c.answers)}" target="_blank">Ключи</a></div></div>`}
function academies(){return `<section class="panel"><h2>25 академий</h2><p class="muted">PDF доступны в распакованном комплекте. Само приложение содержит все интерактивные курсы и встроенное аудио.</p><label>Поиск по названию<input type="text" id="search" value="${esc(search)}" placeholder="Например, Perfect"></label><div class="grid" id="cards">${cat.courses.filter(c=>c.title.toLowerCase().includes(search.toLowerCase())||c.id.includes(search)).map(academyCard).join('')}</div></section>`}
function graph(){let c=byId[graphPart];return `<section class="panel"><h2>Карта знаний</h2><p>250 узлов уроков. Стрелки — рекомендуемая учебная последовательность, а не обязательная блокировка доступа.</p><label>Академия <select id="graphSelect">${cat.courses.map(x=>`<option value="${x.id}" ${x.id===graphPart?'selected':''}>${x.id} · ${esc(x.title)}</option>`).join('')}</select></label><div class="row"><span class="label">Предварительные части →</span>${c.prereq.map(p=>`<button data-graph="${p}">${p} · ${esc(byId[p].title)}</button>`).join('')||'Начальный раздел'}</div><div style="margin:14px 0" class="tile"><h3>${c.id} · ${esc(c.title)}</h3>${c.units.map((u,i)=>{let s=stats(c,u);return `<div class="lessonrow"><span>${i?'↓ ':''}<b>${c.id}.${u.n}</b> ${esc(u.title)} <small class="muted">${s.seen}/23</small></span><button data-unit="${c.id}:${u.n}">Открыть</button></div>`}).join('')}</div><div class="row"><span class="label">Следующие части →</span>${cat.courses.filter(x=>x.prereq.includes(c.id)).map(x=>`<button data-graph="${x.id}">${x.id} · ${esc(x.title)}</button>`).join('')||'Заключительный раздел'}</div></section>`}
function analytics(){let t=total();return `<section class="panel"><h2>Глобальная аналитика</h2><div class="grid">${tile('Все попытки',t.attempts,'Включая повторные')}${tile('Первая точность',pct(t.first,t.seen),'По уникальным выполненным')}${tile('Последняя точность',pct(t.right,t.seen),'По уникальным выполненным')}${tile('Черновики',cat.courses.reduce((n,c)=>n+Object.keys(state.profiles[c.id]?.drafts||{}).length,0),'Сохранённые работы')}</div><div class="tablewrap"><table><thead><tr><th>Академия</th><th>Объём</th><th>Первая</th><th>Последняя</th><th>Повторение</th><th>Экзамен</th></tr></thead><tbody>${cat.courses.map(c=>{let s=stats(c),e=state.profiles[c.id]?.exam;return `<tr><td><button data-open="${c.id}">${c.id}</button> ${esc(c.title)}</td><td>${s.seen}/230</td><td>${pct(s.first,s.seen)}</td><td>${pct(s.right,s.seen)}</td><td>${s.due}</td><td>${e?e.total+'/30 · '+(passed(c)?'зачёт':'повтор'):'—'}</td></tr>`}).join('')}</tbody></table></div></section><section class="panel"><h2>Лаборатории</h2><div class="grid">${cat.labs.map(l=>{let r=Object.values(records(l));return tile(l.title,r.length+'/'+l.count,l.id==='capstone'?'Сохранённые письменные работы':'Первая точность '+pct(r.filter(x=>x.first).length,r.length))}).join('')}</div></section>`}
function labs(){return `<section class="panel"><h2>Практические лаборатории</h2><div class="grid">${cat.labs.map(l=>`<div class="tile"><h3>${esc(l.title)}</h3><p class="muted">${Object.keys(records(l)).length}/${l.count} ${l.id==='capstone'?'работ':'заданий'}</p><button class="primary" data-open="${l.id}">Открыть</button></div>`).join('')}</div><p class="muted">В визуальной лаборатории времён теперь сохраняется результат первой и последней попытки каждого вопроса. Записи голоса сохраняются вручную, если браузер поддерживает микрофон.</p></section>`}
function score(){let qs=examItems(state.exam.variant),groups=cat.courses.map(c=>({c,correct:qs.filter(q=>q.part===c.id&&examAnswerIsCorrect(state.exam,q)).length}));let n=groups.reduce((s,g)=>s+g.correct,0);return {n,groups,pass:n>=200&&groups.every(g=>g.correct>=8)}}
function exam(){let e=state.exam,qs=examItems(e.variant),c=cat.courses[examPart],answered=answeredCount(e);let res=e.submitted?score():null;return `<section class="panel"><div class="label">GRAND MASTERY EXAMINATION</div><h2>250 вопросов · 25 направлений</h2><p>Вариант ${e.variant+1} из 3. По одному вопросу из каждого урока, из существующего банка 750 контрольных вопросов. Без подсказок до завершения. Это учебный тест грамматики, не оценка IELTS.</p><div class="row between"><b id="answered">${answered}/250 заполнено</b><span class="muted">Порог: 200/250 и ≥8/10 в каждой части</span></div>${bar(answered,250)}${res?`<div class="tile"><div class="big">${res.n}/250 · ${res.pass?'Зачёт':'Нужно повторение'}</div><p>${res.groups.filter(g=>g.correct<8).map(g=>g.c.id+': '+g.correct+'/10').join(' · ')||'Все части достигли порога'}</p>${e.gradingVersion===undefined?'<p class="muted">Результат сохранён по прежним правилам проверки.</p>':''}</div>`:''}<label>Часть экзамена <select id="examPart">${cat.courses.map((x,i)=>`<option value="${i}" ${i===examPart?'selected':''}>${x.id} · ${esc(x.title)} (${qs.filter(q=>q.part===x.id&&e.answers[q.key]?.trim()).length}/10)</option>`).join('')}</select></label>${qs.filter(q=>q.part===c.id).map(q=>`<div class="tile" style="margin:8px 0"><div class="label">${q.part}.${q.unit}</div><p>${esc(q.q)}</p><input type="text" aria-label="Ответ ${q.key}" data-answer="${q.key}" maxlength="2000" value="${esc(e.answers[q.key]||'')}" ${e.submitted?'disabled':''}>${e.submitted?`<p class="${examAnswerIsCorrect(e,q)?'ok':'bad'}">${examAnswerIsCorrect(e,q)?'Верно':'Целевой ответ: '+esc(q.a)} · ${esc(q.why)}</p>`:''}</div>`).join('')}<div class="row"><button id="prevPart" ${examPart===0?'disabled':''}>Предыдущая часть</button><button id="nextPart" ${examPart===24?'disabled':''}>Следующая часть</button>${!e.submitted?'<button class="primary" id="gradeAll">Завершить экзамен</button>':''}<button id="newExam">Новый вариант (сброс текущего)</button></div><p id="examMsg" role="status"></p></section>`}
function backup(){return `<section class="panel"><h2>Unified Backup Engine</h2><p>Одна резервная копия включает профили 25 курсов, все шесть лабораторий, письменные черновики и общий экзамен. Записи с микрофона не включаются. Импорт полной копии заменяет текущий профиль; сначала экспортируйте его.</p><button class="primary" id="exportAll">Экспорт JSON</button><label>Восстановить полный профиль <input type="file" id="importAll" accept=".json,application/json"></label><p class="muted">Проверка структуры выполняется до замены данных. Не открывайте неизвестные резервные копии.</p></section><section class="panel"><h2>Перенос из прежних выпусков</h2><p>Экспортируйте JSON из старого приложения. Выберите точный раздел; импорт заменит только его. Для первой части прежний JSON не содержит идентификатор части, поэтому необходимо выбрать её вручную. Перенос файлов из других языковых академий не поддерживается.</p><label>Раздел <select id="legacySelect">${all.filter(x=>x.id!=='tense').map(x=>`<option value="${x.id}">${esc(x.id+' · '+x.title)}</option>`).join('')}</select></label><label>Импорт одного профиля <input type="file" id="importLegacy" accept=".json,application/json"></label><button id="importOrigin">Найти старые профили в этом же origin</button><p class="muted">Импорт из прежней папки/браузера требует JSON; старые данные не удаляются. Поиск в текущем origin импортирует только ещё отсутствующие профили.</p></section>`}
function downloadFile(name, contents, type = 'application/json') {
    const link = document.createElement('a');
    const url = URL.createObjectURL(new Blob([contents], {type}));
    link.href = url;
    link.download = name;
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1500);
}

async function download() {
    await pending;
    refreshProgress();
    if (damaged) {
        const {raw} = fromStorage();
        if (raw !== null) downloadFile('grand-grammar-damaged-profile.json', raw);
    } else {
        downloadFile('grand-grammar-unified-2410-progress.json', JSON.stringify(committed, null, 2));
    }
}
$('quickBackup').onclick = download;

function openModule(id,n,mode){let m=byId[id];assert(m,'Неизвестная академия');refreshProgress();view='Модуль';const token=++nextFrameId;frameSession={id,token,value:state.profiles[id]??null};nav();$('stage').innerHTML=`<div class="row between" style="margin:8px 0"><b>${esc(m.title)}</b><button id="backHome">← Единый кабинет</button></div><p class="muted">Сохраните черновики в модуле перед выходом. Данные отправляются в единый профиль автоматически после проверки или сохранения.</p><iframe id="moduleFrame" title="${esc(m.title)}" allow="microphone"></iframe>`;$('backHome').onclick=()=>go('Обзор');let f=$('moduleFrame');let bridge=`<script>Object.defineProperty(window,'localStorage',{value:{getItem:k=>parent.bridgeGet(${JSON.stringify(id)},k,${token}),setItem:(k,v)=>parent.bridgeSet(${JSON.stringify(id)},k,v,${token})},configurable:true});document.addEventListener('click',e=>{let a=e.target.closest('a[href]');if(!a)return;let h=a.getAttribute('href');if(!h||/^(blob:|data:|#)/i.test(h))return;e.preventDefault();parent.moduleLink(${JSON.stringify(id)},h);});<\/script>`;f.onload=()=>{if(n&&f.contentWindow.__openUnit)f.contentWindow.__openUnit(n,mode)};f.srcdoc=modules[id].replace('<body>','<body>'+bridge)}
window.moduleLink=(id,h)=>{if(/^https?:\/\//i.test(h)){window.open(h,'_blank','noopener');return}let name=h.split('/').pop();if(name==='START-GRAMMAR.html'){go('Академии');return}let m=all.find(x=>x.path.split('/').pop()===name);if(m){openModule(m.id);return}let c=byId[id];if(c.units&&(name===c.pdf.split('/').pop()||name===c.answers.split('/').pop()))window.open(name===c.pdf.split('/').pop()?c.pdf:c.answers,'_blank','noopener');else notice('Ссылка доступна в распакованном исходном комплекте: '+h)};
const answeredCount = exam => Object.values(exam.answers).filter(answer => answer.trim()).length;
function updateExamCount() {
    if ($('answered')) $('answered').textContent = answeredCount(state.exam) + '/250 заполнено';
}

function withAnswer(profile, key, value) {
    return {...profile, exam: {...profile.exam, answers: {...profile.exam.answers, [key]: value}}};
}

function bindAnswer(input) {
    const key = input.dataset.answer;
    const {variant, attemptId} = state.exam;
    let last = input.value;
    input.oninput = () => {
        const expected = last;
        const value = input.value.slice(0, 2000);
        last = value;
        state = withAnswer(state, key, value);
        updateExamCount();
        changeProgress(profile => {
            const exam = profile.exam;
            assert(exam.variant === variant && exam.attemptId === attemptId && !exam.submitted, conflictMessage);
            const current = exam.answers[key] ?? '';
            assert(current === expected || current === value, conflictMessage);
            return withAnswer(profile, key, value);
        }, {
            recovery: {
                label: 'Скачать несохранённый ответ', name: 'grand-grammar-answer-' + key.replace(':', '-') + '.txt',
                type: 'text/plain', contents: value,
            },
        });
    };
}

async function gradeExam() {
    const button = $('gradeAll');
    const expected = state.exam;
    if (answeredCount(expected) !== 250) {
        $('examMsg').textContent = 'Заполните все 250 ответов.';
        return;
    }
    button.disabled = true;
    const saved = await changeProgress(profile => {
        assert(same(profile.exam, expected) && !profile.exam.submitted, conflictMessage);
        return {...profile, exam: {
            ...profile.exam, submitted: true, date: Date.now(), gradingVersion: currentGradingVersion,
        }};
    });
    await pending;
    if (saved && view === 'Общий экзамен') render();
    else if (button.isConnected) button.disabled = false;
}

async function startNextExam() {
    const button = $('newExam');
    const expected = state.exam;
    if (!confirm('Начать следующий вариант? Текущий экзамен будет заменён.')) return;
    button.disabled = true;
    const saved = await changeProgress(profile => {
        assert(same(profile.exam, expected), conflictMessage);
        return {...profile, exam: {
            variant: (expected.variant + 1) % 3, answers: {}, submitted: false, date: null,
            attemptId: Date.now() + '-' + Math.random().toString(36).slice(2),
        }};
    });
    await pending;
    if (saved && view === 'Общий экзамен') {
        examPart = 0;
        render();
    } else if (button.isConnected) button.disabled = false;
}

function bindExam() {
    const openPart = index => {
        refreshProgress();
        examPart = index;
        render();
    };
    $('examPart').onchange = event => openPart(Number(event.target.value));
    $('prevPart').onclick = () => openPart(examPart - 1);
    $('nextPart').onclick = () => openPart(examPart + 1);
    $('stage').querySelectorAll('[data-answer]').forEach(bindAnswer);
    if ($('gradeAll')) $('gradeAll').onclick = gradeExam;
    $('newExam').onclick = startNextExam;
}

async function readFile(input) {
    const file = input.files[0];
    input.value = '';
    assert(file && file.size <= 25000000, 'Выберите JSON размером не более 25 МБ');
    return JSON.parse(await file.text());
}

function profileVersion() {
    if (!memoryOnly) {
        const {raw} = fromStorage();
        if (!memoryOnly) return raw;
    }
    return JSON.stringify(committed);
}

const importError = 'Импорт отклонён. ';
const restored = message => notice(message + (memoryOnly ? ' в памяти. Экспортируйте копию перед закрытием.' : '.'));

async function importFull(input) {
    try {
        const next = validate(await readFile(input));
        await pending;
        const expected = profileVersion();
        if (!confirm('Заменить весь текущий профиль?')) return;
        const saved = await queueWrite(() => {
            assert(profileVersion() === expected, conflictMessage);
            commitProfile(next, false);
        }, {prefix: importError});
        if (saved) restored('Полный профиль восстановлен');
    } catch (error) {
        notice(importError + error.message);
    }
}

async function importModule(input, id) {
    try {
        const next = validateProfile(byId[id], await readFile(input));
        await pending;
        refreshProgress();
        const expected = state.profiles[id] ?? null;
        if (!confirm('Заменить профиль ' + id + '?')) return;
        const saved = await changeProgress(profile => {
            assert(same(profile.profiles[id] ?? null, expected), conflictMessage);
            return withModule(profile, id, next);
        }, {prefix: importError});
        if (saved) restored('Профиль ' + id + ' восстановлен');
    } catch (error) {
        notice(importError + error.message);
    }
}

async function importFromOrigin() {
    let added = 0, rejected = 0;
    const saved = await changeProgress(profile => {
        let next = profile;
        for (const course of all) {
            if (next.profiles[course.id]) continue;
            try {
                const raw = localStorage.getItem(course.key);
                if (raw !== null) {
                    next = withModule(next, course.id, validateProfile(course, JSON.parse(raw)));
                    added++;
                }
            } catch {
                rejected++;
            }
        }
        return next;
    }, {prefix: importError});
    if (saved) notice('Импортировано профилей ' + added + '. Отклонено ' + rejected + '.');
}

function bind() {
    const stage = $('stage');
    stage.querySelectorAll('[data-open]').forEach(button => button.onclick = () => openModule(button.dataset.open));
    stage.querySelectorAll('[data-unit]').forEach(button => button.onclick = () => {
        const [id, n] = button.dataset.unit.split(':');
        openModule(id, +n);
    });
    stage.querySelectorAll('[data-review]').forEach(button => button.onclick = () => openModule(button.dataset.review, 1, 'review'));
    stage.querySelectorAll('[data-graph]').forEach(button => button.onclick = () => {
        graphPart = button.dataset.graph;
        render();
    });
    if ($('search')) $('search').oninput = event => {
        search = event.target.value;
        $('cards').innerHTML = cat.courses.filter(course => course.title.toLowerCase().includes(search.toLowerCase())
            || course.id.includes(search)).map(academyCard).join('');
        $('cards').querySelectorAll('[data-open]').forEach(button => button.onclick = () => openModule(button.dataset.open));
    };
    if ($('graphSelect')) $('graphSelect').onchange = event => {
        graphPart = event.target.value;
        render();
    };
    if ($('examPart')) bindExam();
    if ($('exportAll')) {
        $('exportAll').onclick = download;
        $('importAll').onchange = event => importFull(event.target);
        $('importLegacy').onchange = event => importModule(event.target, $('legacySelect').value);
        $('importOrigin').onclick = importFromOrigin;
    }
}

function render(){nav();let views={'Обзор':overview,'Академии':academies,'Маршрут':()=>`<section class="panel"><h2>Адаптивный маршрут</h2><p>Сначала ошибки, затем просроченные задания и неполные темы. Предварительные части повышают приоритет готовых к изучению тем; доступ остаётся свободным.</p>${routeHTML()}</section>`,'Карта знаний':graph,'Аналитика':analytics,'Общий экзамен':exam,'Лаборатории':labs,'Резервная копия':backup};$('stage').innerHTML=views[view]();bind()}
initializeProgress();
render();
