const legacyRussianKey = 'lingua.studio.v1';
let storedRussianProfile = null;
let russianStorageNote = '';
let cannotLoadRussianProfile = false;
let russianNeedsMigration = false;

const russianDictionary = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const russianInt = (value, min, max) => Number.isInteger(value) && value >= min && value <= max;
const russianString = value => typeof value === 'string';
const russianMap = (value, valid) => value == null || russianDictionary(value) && Object.values(value).every(valid);
const russianResult = value => russianDictionary(value) && russianInt(value.score, 0, 100)
    && typeof value.ok === 'boolean' && russianString(value.date);

function russianBackupIsValid(profile) {
    if (!russianDictionary(profile) || profile.version !== 1 || !Array.isArray(profile.events)
        || !validBackup({ ...fresh(), ...profile })) return false;
    const course = profile.russian5;
    if (course == null) return true;
    const {diag, cursor, history, imported, source, vocabIndex} = course;
    return russianDictionary(course)
        && (diag == null || russianDictionary(diag) && russianInt(diag.correct, 0, 20)
            && russianInt(diag.recommend, 1, 3) && russianString(diag.date))
        && (cursor == null || russianDictionary(cursor) && russianInt(cursor.level, 1, 12)
            && russianInt(cursor.page, 1, 100) && russianString(cursor.mode))
        && russianMap(course.done, lesson => russianDictionary(lesson) && Object.values(lesson).every(russianResult))
        && russianMap(course.errors, item => russianDictionary(item) && russianInt(item.count, 1, Number.MAX_SAFE_INTEGER)
            && russianInt(item.step, 0, 4) && Number.isFinite(item.due) && russianString(item.actual))
        && russianMap(course.keys, count => russianInt(count, 0, Number.MAX_SAFE_INTEGER))
        && russianMap(course.drafts, russianString)
        && (history == null || Array.isArray(history) && history.every(entry => russianResult(entry)
            && russianInt(entry.level, 1, 12) && russianInt(entry.page, 1, 100) && russianString(entry.mode)))
        && (imported == null || Array.isArray(imported) && imported.every(russianString))
        && (source == null || russianString(source))
        && (vocabIndex == null || russianInt(vocabIndex, 0, Number.MAX_SAFE_INTEGER));
}

function loadRussianProgress() {
    try {
        storedRussianProfile = localStorage.getItem(KEY);
        if (storedRussianProfile !== null) {
            const profile = JSON.parse(storedRussianProfile);
            if (!russianBackupIsValid(profile)) throw new Error('Профиль не удалось прочитать.');
            return { ...fresh(), ...profile };
        }

        const legacy = JSON.parse(localStorage.getItem(legacyRussianKey));
        if (russianBackupIsValid(legacy) && russianDictionary(legacy.russian5)) {
            russianNeedsMigration = true;
            return { ...fresh(), ...legacy };
        }
    } catch {
        cannotLoadRussianProfile = storedRussianProfile !== null;
        russianStorageNote = 'Профиль не удалось открыть. Если есть резервная копия, загрузите её в настройках.';
    }
    return fresh();
}

function updateRussianStorageNotice(message) {
    russianStorageNote = message;
    storageOK = !message;
    const notice = $('storage-warning');
    if (notice) {
        notice.textContent = message || 'Локальное сохранение включено.';
    }
}

function save(replacement = null) {
    const initial = S;
    const data = JSON.stringify(replacement ?? initial);
    const write = () => {
        try {
            if (!replacement && S !== initial) return false;
            const current = localStorage.getItem(KEY);
            if (current !== storedRussianProfile) {
                updateRussianStorageNotice('Профиль изменён в другой вкладке. Экспортируйте работу из этой вкладки перед перезагрузкой.');
                return;
            }
            if (cannotLoadRussianProfile && !replacement) {
                updateRussianStorageNotice('Сохранённая копия повреждена. Загрузите действительную копию в настройках.');
                return;
            }
            localStorage.setItem(KEY, data);
            storedRussianProfile = data;
            if (replacement) S = replacement;
            cannotLoadRussianProfile = false;
            updateRussianStorageNotice('');
            return true;
        } catch {
            updateRussianStorageNotice('Браузер не сохранил изменения. Экспортируйте резервную копию перед закрытием.');
        }
    };
    if (navigator.locks) {
        return navigator.locks.request(KEY, write).catch(() => {
            updateRussianStorageNotice('Сохранение не удалось. Экспортируйте резервную копию перед закрытием.');
        });
    }
    return write();
}

async function restoreRussianProgress(profile) {
    const restored = await save({ ...fresh(), ...profile });
    if (restored) render();
    if (view === 'settings' && $('feedback')) {
        $('feedback').textContent = restored ? 'Копия восстановлена.' : russianStorageNote;
    }
}
