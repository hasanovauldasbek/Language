(() => {
    const $ = id => document.getElementById(id);
    const questions = JSON.parse($('c5data').textContent);
    const legacyKey = 'lingua.en.grammar.checkpoint.v24';
    const key = legacyKey + '.attempts.v1';
    const bank = 'english-2.4-levels-01-05';
    const esc = value => String(value).replace(/[&<>"']/g, char => (
        {'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'}[char]
    ));
    const emptyDraft = () => questions.map(() => null);
    const fresh = () => ({schema:1, bank, draft:emptyDraft(), last:null});
    const mark = answers => questions.map((q, index) => answers[index] === q.answer);
    const validAnswers = (values, complete) => Array.isArray(values) && values.length === questions.length
        && values.every((value, index) => (!complete && value === null)
            || Number.isInteger(value) && value >= 0 && value < questions[index].options.length);
    const validDate = date => Number.isSafeInteger(date) && date >= 0 && date <= 8.64e15;
    const validLast = last => last && validAnswers(last.answers, true) && validDate(last.date)
        && Array.isArray(last.marks) && last.marks.length === questions.length
        && mark(last.answers).every((correct, index) => last.marks[index] === correct);
    const valid = profile => profile && profile.schema === 1 && profile.bank === bank
        && validAnswers(profile.draft, false) && (profile.last === null || validLast(profile.last));

    let profile = fresh();
    let stored = null;
    let blocked = false;
    let migrate = false;
    try {
        stored = localStorage.getItem(key);
        if (stored !== null) {
            const current = JSON.parse(stored);
            if (!valid(current)) throw new Error('Резервная копия экзамена повреждена.');
            profile = current;
        } else {
            const legacy = JSON.parse(localStorage.getItem(legacyKey));
            if (validAnswers(legacy?.answers, true) && validDate(legacy.date)) {
                profile.last = {answers:legacy.answers, date:legacy.date, marks:mark(legacy.answers)};
                migrate = true;
            }
        }
    } catch {
        blocked = stored !== null;
        $('c5storage').textContent = 'Прогресс экзамена не удалось прочитать. Можно загрузить резервную копию.';
    }

    function save(replacement = null) {
        const initial = profile;
        const data = JSON.stringify(replacement ?? initial);
        const write = () => {
            try {
                if (!replacement && profile !== initial) return false;
                if (blocked && !replacement) throw new Error('Сначала восстановите корректную копию экзамена.');
                if (stored !== localStorage.getItem(key)) {
                    throw new Error('Другая вкладка обновила экзамен. Скачайте копию текущей работы перед перезагрузкой.');
                }
                localStorage.setItem(key, data);
                stored = data;
                blocked = false;
                if (replacement) profile = replacement;
                $('c5storage').textContent = replacement ? 'Копия экзамена восстановлена.' : 'Прогресс экзамена сохранён.';
                return true;
            } catch (error) {
                $('c5storage').textContent = `Не удалось сохранить прогресс. ${error.message || 'Скачайте резервную копию.'}`;
                return false;
            }
        };
        if (navigator.locks) {
            return navigator.locks.request(key, write).catch(() => {
                $('c5storage').textContent = 'Не удалось сохранить прогресс. Скачайте резервную копию.';
                return false;
            });
        }
        return write();
    }

    function score(marks) {
        return [1, 2, 3, 4, 5].map(level => {
            const items = questions.map((q, index) => q.level === level ? index : -1).filter(index => index >= 0);
            return {level, total:items.length, correct:items.filter(index => marks[index]).length};
        });
    }

    function render() {
        $('c5prior').textContent = profile.last
            ? 'Последняя попытка: ' + score(profile.last.marks).map(level => `L${level.level}: ${level.correct}/${level.total}`).join(' · ')
            : '';
        $('c5questions').innerHTML = questions.map((q, index) =>
            `<fieldset class="tile" style="margin-bottom:12px"><legend><b>${q.id}. [L${q.level}] ${esc(q.q)}</b></legend>`
            + q.options.map((option, value) =>
                `<label><input type="radio" name="c5q${q.id}" data-question="${index}" value="${value}" ${profile.draft[index] === value ? 'checked' : ''}> ${esc(option)}</label>`
            ).join('') + '</fieldset>').join('');
        $('c5grade').disabled = false;
        $('c5result').textContent = '';
    }

    $('c5questions').onchange = event => {
        const input = event.target;
        if (!input.matches('input[data-question]')) return;
        profile.draft[Number(input.dataset.question)] = Number(input.value);
        save();
    };

    $('c5grade').onclick = () => {
        const remaining = profile.draft.filter(value => value === null).length;
        if (remaining) {
            $('c5result').textContent = 'Осталось ответить: ' + remaining;
            return;
        }
        const answers = profile.draft;
        const marks = mark(answers);
        const levels = score(marks);
        const pass = levels.every(level => level.correct / level.total >= .8);
        const total = marks.filter(Boolean).length;
        profile = {...profile, draft:emptyDraft(), last:{answers, date:Date.now(), marks}};
        save();
        $('c5result').innerHTML = `<h3>${total}/${questions.length} — ${pass ? 'Цель достигнута' : 'Нужно повторение'}</h3>`
            + levels.map(level => `<p>Уровень ${level.level}: ${level.correct}/${level.total} (${Math.round(100 * level.correct / level.total)}%)</p>`).join('')
            + questions.map((q, index) => `<p>${q.id}. ${marks[index] ? 'Верно' : 'Повторить L' + q.level + ' / Unit ' + q.unit + ' — ' + esc(q.options[q.answer])} · ${esc(q.why)}</p>`).join('');
        $('c5questions').querySelectorAll('input').forEach(input => { input.disabled = true; });
        $('c5grade').disabled = true;
    };

    $('c5reset').onclick = () => {
        if (profile.draft.some(value => value !== null) && !confirm('Удалить ответы незавершённой попытки?')) return;
        profile.draft = emptyDraft();
        save();
        render();
    };
    $('c5export').onclick = () => {
        const anchor = document.createElement('a');
        const url = URL.createObjectURL(new Blob([JSON.stringify(profile, null, 2)], {type:'application/json'}));
        anchor.href = url;
        anchor.download = 'lingua-english-checkpoint.json';
        anchor.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
    };
    $('c5import').onchange = async event => {
        const input = event.target;
        try {
            const file = input.files[0];
            if (!file) return;
            if (file.size > 256000) throw new Error('Файл слишком большой.');
            const data = JSON.parse(await file.text());
            if (!valid(data)) throw new Error('Выберите резервную копию экзамена Levels 01–05.');
            if ((profile.last || profile.draft.some(value => value !== null))
                && !confirm('Заменить текущую попытку и результат экзамена резервной копией?')) return;
            if (await save(data)) render();
        } catch (error) {
            $('c5storage').textContent = `Импорт отклонён. ${error.message}`;
        } finally {
            input.value = '';
        }
    };
    render();
    if (migrate) save();
})();
