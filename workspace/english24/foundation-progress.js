const foundationProfileKey = `${key}.active`;
let foundationRaw = null;
let foundationMigration = false;
let foundationUnreadable = false;

function loadFoundationProgress() {
    try {
        foundationRaw = localStorage.getItem(foundationProfileKey);
        const raw = foundationRaw ?? localStorage.getItem(key);
        if (raw === null) return clean();
        const profile = JSON.parse(raw);
        if (!valid(profile)) throw new Error('Неверная схема');
        foundationMigration = foundationRaw === null;
        return profile;
    } catch {
        foundationUnreadable = foundationRaw !== null;
        el('fstorage').textContent = 'Прогресс Foundation не удалось открыть. Можно загрузить резервную копию.';
        return clean();
    }
}

function save(replacement = null) {
    const initial = S;
    const data = JSON.stringify(replacement ?? initial);
    const notice = el('fstorage');
    const failed = () => {
        notice.textContent = 'Браузер не сохранил прогресс. Скачайте копию текущей работы перед выходом.';
        return false;
    };
    const write = () => {
        if (!replacement && S !== initial) return false;
        try {
            if (foundationUnreadable && !replacement) {
                notice.textContent = 'Профиль повреждён. Загрузите действительную резервную копию.';
                return false;
            }
            if (foundationRaw !== localStorage.getItem(foundationProfileKey)) {
                notice.textContent = 'Другая вкладка сохранила изменения. Скачайте копию работы из этой вкладки перед перезагрузкой.';
                return false;
            }
            localStorage.setItem(foundationProfileKey, data);
            foundationRaw = data;
            foundationUnreadable = false;
            if (replacement) S = replacement;
            notice.textContent = '';
            return true;
        } catch {
            return failed();
        }
    };
    return navigator.locks ? navigator.locks.request(foundationProfileKey, write).catch(failed) : write();
}
