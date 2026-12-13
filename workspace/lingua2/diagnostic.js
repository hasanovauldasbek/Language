// Active diagnostic. The course, bank and lesson controls come from LINGUA 2.0.
const DIAGNOSTIC_VERSION = 2;
const LEGACY_LINGUA2_KEY = 'lingua.studio.v1';
const LANGUAGE_SKILLS = new Set(['Грамотность', 'Лексика']);
const TYPING_FLOOR = 95;
const DIAGNOSTIC_ROUTE = '#diagnosis';

function shuffleOptions(question) {
    const order = question.options.map((_, index) => index);
    for (let index = order.length - 1; index > 0; index--) {
        const swap = Math.floor(Math.random() * (index + 1));
        [order[index], order[swap]] = [order[swap], order[index]];
    }
    return order;
}

function diagnosticScores(record, code = S.lang) {
    const answers = BANK[code].map((question, index) => ({
        ...question,
        chosen: record.answers[index],
        ok: question.a === record.answers[index],
    }));
    const language = answers.filter(answer => LANGUAGE_SKILLS.has(answer.cat));
    const workplace = answers.filter(answer => !LANGUAGE_SKILLS.has(answer.cat));
    const current = record.version === DIAGNOSTIC_VERSION;
    const readyForLevel11 = current && language.length > 0 && language.every(answer => answer.ok)
        && record.typing?.accuracy >= TYPING_FLOOR && Boolean(record.text.trim());
    const recommend = readyForLevel11 ? 11 : 1;
    return {answers, language, workplace, current, recommend};
}

function isAcademyRecord(value) {
    return value && typeof value === 'object' && !Array.isArray(value);
}

function isOptionIndex(index, question) {
    return Number.isInteger(index) && index >= 0 && index < question.options.length;
}

function validDiagnosticAnswers(answers, questions) {
    return Array.isArray(answers) && answers.length <= questions.length
        && answers.every((answer, index) => answer === -1 || isOptionIndex(answer, questions[index]));
}

function validDiagnosticOrder(order, question) {
    return Array.isArray(order) && order.length === question.options.length
        && new Set(order).size === order.length && order.every(index => isOptionIndex(index, question));
}

function restoreTyping(stats) {
    if (stats?.skipped === true) return {skipped: true};
    if (Number.isFinite(stats?.accuracy) && stats.accuracy >= 0 && stats.accuracy <= 100
        && Number.isFinite(stats.cpm) && stats.cpm >= 0
        && Number.isFinite(stats.seconds) && stats.seconds >= 0) {
        return {accuracy: stats.accuracy, cpm: stats.cpm, seconds: stats.seconds};
    }
    return null;
}

function restoreDiagnosticResult(record, code) {
    const questions = BANK[code];
    if (!validDiagnosticAnswers(record?.answers, questions) || record.answers.length !== questions.length) {
        return null;
    }
    const result = {
        version: record.version === DIAGNOSTIC_VERSION ? DIAGNOSTIC_VERSION : 1,
        date: typeof record.date === 'string' ? record.date : '',
        answers: record.answers,
        typing: restoreTyping(record.typing),
        text: typeof record.text === 'string' ? record.text : '',
    };
    return {...result, recommend: diagnosticScores(result, code).recommend};
}

function newDiagnosticSession(code) {
    return {
        version: DIAGNOSTIC_VERSION,
        orders: BANK[code].map(shuffleOptions),
        answers: [],
        typing: null,
        typed: '',
        started: null,
        text: '',
    };
}

function restoreDiagnosticSession(record, code) {
    const questions = BANK[code];
    if (!validDiagnosticAnswers(record?.answers, questions)) return null;
    return {
        version: record.version === DIAGNOSTIC_VERSION ? DIAGNOSTIC_VERSION : 1,
        orders: questions.map((question, index) => {
            const order = record.orders?.[index];
            return validDiagnosticOrder(order, question) ? order : shuffleOptions(question);
        }),
        answers: record.answers,
        typing: record.answers.length === questions.length ? restoreTyping(record.typing) : null,
        typed: typeof record.typed === 'string' ? record.typed : '',
        started: Number.isFinite(record.started) && record.started > 0 ? record.started : null,
        text: typeof record.text === 'string' ? record.text : '',
    };
}

function restoreLingua2Profile(source) {
    const restored = {
        ...fresh(),
        lang: source.lang,
        theme: source.theme,
        events: source.events,
        cards: source.cards,
        drafts: source.drafts,
        daily: isAcademyRecord(source.daily) ? source.daily : {},
        academy2: {},
    };
    for (const code of Object.keys(BANK)) {
        const old = source.academy2?.[code];
        if (!isAcademyRecord(old) || !Number.isInteger(old.level)
            || old.level < 1 || old.level > 100 || !Array.isArray(old.done)) continue;
        restored.academy2[code] = {
            level: old.level,
            done: [...new Set(old.done.filter(level => Number.isInteger(level) && level >= 1 && level <= 100))],
            works: isAcademyRecord(old.works) ? old.works : {},
            diag: restoreDiagnosticResult(old.diag, code),
            session: restoreDiagnosticSession(old.session, code),
        };
    }
    return restored;
}

function loadLingua2Profile() {
    try {
        const active = localStorage.getItem(KEY);
        if (active !== null) {
            const saved = JSON.parse(active);
            if (validBackup(saved)) S = restoreLingua2Profile(saved);
            return;
        }
        const archived = JSON.parse(localStorage.getItem(LEGACY_LINGUA2_KEY));
        if (!validBackup(archived)) return;
        const restored = restoreLingua2Profile(archived);
        if (Object.keys(restored.academy2).length) {
            S = restored;
            save();
        }
    } catch {
        // The core can run with an in-memory profile when storage is unavailable.
    }
}

function finishActiveDiagnosis(profile, text) {
    const attempt = profile.session;
    profile.diag = restoreDiagnosticResult({
        version: attempt.version,
        date: new Date().toISOString(),
        answers: attempt.answers,
        typing: attempt.typing,
        text,
    }, S.lang);
    profile.session = null;
    save();
    go('profile');
}

function renderDiagnosticChoices(attempt, bank) {
    const index = attempt.answers.length;
    const question = bank[index];
    $('app').innerHTML = `
        ${header('Входная диагностика', 'Выберите один ответ. Разбор откроется после завершения.')}
        <div class="panel section">
            <div class="row between">
                <span class="tag">${index + 1} / ${bank.length}</span>
                <span class="small">${esc(question.cat)}</span>
            </div>
            <div class="bar"><i style="width:${index / bank.length * 100}%"></i></div>
            <h2 class="section" id="diag-question" tabindex="-1">${esc(question.q)}</h2>
            <div class="choices section">
                ${attempt.orders[index].map(option => `
                    <button class="ghost" data-assess="${option}" style="display:block;width:100%;text-align:left;margin:8px 0">
                        ${esc(question.options[option])}
                    </button>`).join('')}
            </div>
            <button class="ghost" id="skipDiag">Не знаю / пропустить</button>
        </div>`;
    function submit(answer) {
        attempt.answers.push(answer);
        save();
        render();
    }
    for (const button of document.querySelectorAll('[data-assess]')) {
        button.onclick = () => submit(Number(button.dataset.assess));
    }
    $('skipDiag').onclick = () => submit(-1);
    $('diag-question').focus({preventScroll: true});
}

function renderDiagnosticTyping(attempt) {
    const target = lang().typing[0];
    $('app').innerHTML = `
        ${header('Диагностика печати', 'Таймер начинается при первом вводе и продолжает идти при перезагрузке.')}
        <div class="panel section">
            <div class="target">${esc(target)}</div>
            <label for="dType">Перепечатайте полный текст</label>
            <textarea id="dType" class="typing" spellcheck="false"></textarea>
            <p id="dCount" aria-live="polite"></p>
            <button id="dFinish" class="primary">Завершить набор</button>
            <button id="dSkip" class="ghost">Пропустить набор</button>
        </div>`;
    const input = $('dType');
    input.value = attempt.typed;
    function updateCount() {
        const length = Array.from(input.value).length;
        $('dCount').textContent = `${length} знаков`;
        $('dFinish').disabled = length < Array.from(target).length;
    }
    function recordTyping(result) {
        attempt.typing = result;
        attempt.typed = '';
        attempt.started = null;
        save();
        render();
    }
    input.onpaste = input.ondrop = event => event.preventDefault();
    input.oninput = () => {
        attempt.started ??= Date.now();
        attempt.typed = input.value;
        updateCount();
        save();
    };
    $('dFinish').onclick = () => {
        const seconds = (Date.now() - (attempt.started ?? Date.now())) / 1000;
        recordTyping(typingStats(input.value, target, Math.max(0, seconds)));
    };
    $('dSkip').onclick = () => recordTyping({skipped: true});
    updateCount();
}

function renderDiagnosticWriting(profile) {
    const attempt = profile.session;
    $('app').innerHTML = `
        ${header('Письменная проба', 'Напишите самостоятельно 3–6 предложений на выбранном языке.')}
        <div class="panel section">
            <div class="target">${esc(lang().writing[0].task)}</div>
            <label for="dWrite">Ваш текст</label>
            <textarea id="dWrite" placeholder="Проблема, идея, аргументы, следующий шаг…"></textarea>
            <p>Проба сохраняется для разбора. Приложение учитывает её наличие и оставляет оценку качества преподавателю.</p>
            <button id="dDone" class="primary">Сохранить пробу и увидеть результат</button>
            <button id="dSkipWrite" class="ghost">Пропустить письменную пробу</button>
        </div>`;
    const input = $('dWrite');
    const finish = $('dDone');
    input.value = attempt.text;
    finish.disabled = !input.value.trim();
    input.oninput = () => {
        attempt.text = input.value;
        finish.disabled = !input.value.trim();
        save();
    };
    finish.onclick = () => finishActiveDiagnosis(profile, input.value.trim());
    $('dSkipWrite').onclick = () => finishActiveDiagnosis(profile, '');
}

function renderActiveDiagnosis() {
    nav();
    const learner = state2();
    const attempt = learner.session;
    const bank = BANK[S.lang];
    if (!attempt) {
        $('app').innerHTML = `
            ${header('Входная диагностика', 'Раздельные результаты по языку и письменности.')}
            <div class="panel section">
                <h2>${bank.length} вопросов, набор текста и письменная проба</h2>
                <p>Результаты показывают внутренний маршрут. Пояснения к ответам доступны после завершения.</p>
                <button id="beginDiag" class="primary">${learner.diag ? 'Пройти заново' : 'Начать диагностику'}</button>
                ${learner.diag ? '<button data-go="profile">Последний результат</button>' : ''}
            </div>`;
        $('beginDiag').onclick = () => {
            learner.session = newDiagnosticSession(S.lang);
            save();
            render();
        };
    } else if (attempt.answers.length < bank.length) {
        renderDiagnosticChoices(attempt, bank);
    } else if (!attempt.typing) {
        renderDiagnosticTyping(attempt);
    } else {
        renderDiagnosticWriting(learner);
    }
}

function scoreText(answers) {
    return `${answers.filter(answer => answer.ok).length} / ${answers.length}`;
}

profile = function activeDiagnosticProfile() {
    const learner = state2();
    const result = learner.diag;
    if (!result) {
        return `${header('Индивидуальный профиль', 'Здесь появится результат входной диагностики.')}
            <button data-go="diagnosis" class="primary">Начать</button>`;
    }
    const {answers, language, workplace, current, recommend} = diagnosticScores(result);
    const typing = result.typing && !result.typing.skipped
        ? `${result.typing.accuracy}% точность · ${result.typing.cpm} зн./мин` : 'Пропущено';
    const languageDetail = [...LANGUAGE_SKILLS].map(skill =>
        `${skill} ${scoreText(language.filter(answer => answer.cat === skill))}`).join(' · ');
    const workplaceDetail = [...new Set(workplace.map(answer => answer.cat))].map(skill =>
        `${skill} ${scoreText(workplace.filter(answer => answer.cat === skill))}`).join(' · ');
    return `
        ${header('Индивидуальный профиль', 'Результаты входной диагностики по выбранному языку.')}
        <div class="hero">
            <div>
                <div class="eyebrow">Предварительная рекомендация</div>
                <h1>Старт с уровня ${recommend}</h1>
                <p>${answers.filter(answer => answer.ok).length} из ${answers.length} правильных ответов.</p>
                <p>Это внутренний маршрут курса. Для старта с уровня 11 нужны все верные ответы по грамотности и лексике, точность набора от ${TYPING_FLOOR}% и сохранённая письменная проба. Качество пробы оценивается отдельно.</p>
                ${current ? '' : '<p>Сохранён прежний результат. Пройдите обновлённую диагностику для новой рекомендации.</p>'}
            </div>
            <button id="acceptPlacement">${learner.done.length ? 'Продолжить текущий маршрут' : 'Начать рекомендованный маршрут'}</button>
        </div>
        <div class="grid two">
            <section class="panel" id="language-result">
                <h2>Грамотность и лексика</h2>
                <p><strong>${scoreText(language)}</strong> · ${esc(languageDetail)}</p>
            </section>
            <section class="panel" id="workplace-result">
                <h2>Профессиональные задания</h2>
                <p><strong>${scoreText(workplace)}</strong> · ${esc(workplaceDetail)}</p>
            </section>
            <section class="panel">
                <h2>Набор текста</h2>
                <p>${typing}</p>
            </section>
            <section class="panel">
                <h2>Письменная проба</h2>
                <pre>${esc(result.text || 'Пропущено')}</pre>
                ${result.text ? '<button id="copySample">Скопировать запрос на экспертный разбор</button>' : ''}
            </section>
        </div>
        <div class="panel section">
            <button id="fromOne" class="ghost">${learner.done.length ? 'Открыть текущий маршрут' : 'Начать с уровня 1'}</button>
            <button data-go="diagnosis">К диагностике</button>
        </div>
        <div class="panel section">
            <h2>Разбор ответов</h2>
            ${answers.map((question, index) => `
                <details>
                    <summary>${index + 1}. ${question.ok ? 'Верно' : 'Повторить'} · ${esc(question.cat)}</summary>
                    <p>${esc(question.q)}</p>
                    <p>Ваш ответ: ${esc(question.options[question.chosen] || 'Пропущено')}</p>
                    <strong>${esc(question.options[question.a])}</strong>
                    <p>${esc(question.why)}</p>
                </details>`).join('')}
        </div>`;
};

const renderAcademy2 = render;
render = function () {
    if (view === 'diagnosis') renderActiveDiagnosis();
    else renderAcademy2();
};

const goAcademy2 = go;
go = function (destination, ...options) {
    const url = new URL(location.href);
    if (destination === 'diagnosis' || url.hash === DIAGNOSTIC_ROUTE) {
        url.hash = destination === 'diagnosis' ? DIAGNOSTIC_ROUTE : '';
        history.replaceState(null, '', url);
    }
    goAcademy2(destination, ...options);
};

loadLingua2Profile();
if (location.hash === DIAGNOSTIC_ROUTE) view = 'diagnosis';
