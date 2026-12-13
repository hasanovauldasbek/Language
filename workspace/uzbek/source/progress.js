const progressKey = 'lingua-6-uzbek-v2';
const legacyProgressKey = 'lingua-6-uzbek-v1';
const scripts = ['lot', 'cyr'];
const spellingQuestions = 30;
const diagnosticQuestions = 40;
const blank = () => ({
  completed: {}, errors: {}, typing: [], hands: [], drafts: {},
  diagnostic: null, diagnosticAttempt: null, imports: [], letter: {}, pos: [1, 1, 0],
});
const initial = () => ({ schema: 2, script: 'lot', lot: blank(), cyr: blank() });

class ProgressError extends Error {}

const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);
const between = (value, min, max) => Number.isInteger(value) && min <= value && value <= max;
const date = value => between(value, 0, 8640000000000000);
const text = value => typeof value === 'string';
const boolean = value => typeof value === 'boolean';
const lessonId = /^(?:[1-9]|1[0-9]|20)-(?:[1-9]|10)-[0-9]$/;
const documentId = /^doc-(?:1[5-9]|20)-(?:[1-9]|10)$/;
const validEntries = (value, check) => object(value) && Object.entries(value).every(check);
const validList = (value, check) => Array.isArray(value) && value.every(item => object(item) && check(item));
const lessonLocation = item => between(item.l, 1, 20) && between(item.u, 1, 10);
const recommendedLevel = (spelling, grammar) => spelling < 18 ? 1 : spelling < 26 ? 2 : grammar < 8 ? 4 : 7;

function validAttempt(attempt) {
  return attempt === null || (
    object(attempt) && text(attempt.id) && attempt.id.length > 0 && attempt.id.length <= 120
    && between(attempt.index, 0, diagnosticQuestions - 1)
    && Array.isArray(attempt.answers) && attempt.answers.every(boolean)
    && between(attempt.answers.length, attempt.index, attempt.index + 1)
    && Array.isArray(attempt.order) && attempt.order.length === diagnosticQuestions && attempt.order.every(boolean)
  );
}

function validateSection(section, name, schema) {
  if (!object(section)) throw new ProgressError('Отсутствует профиль «' + name + '».');
  const checks = {
    completed: validEntries(section.completed, ([id, timestamp]) => lessonId.test(id) && date(timestamp)),
    errors: validEntries(section.errors, ([word, error]) => word.length > 0 && object(error)
      && error.expected === word && text(error.wrong) && text(error.kind)
      && between(error.attempts, 1, Number.MAX_SAFE_INTEGER) && between(error.stage, 0, 5) && date(error.due)),
    typing: validList(section.typing, item => lessonLocation(item) && date(item.date)
      && between(item.acc, 0, 100) && between(item.cpm, 0, Number.MAX_SAFE_INTEGER)
      && Number.isFinite(item.sec) && item.sec >= 1),
    hands: validList(section.hands, item => lessonLocation(item) && date(item.date)
      && ['left', 'right'].includes(item.hand) && between(item.score, 1, 5)
      && Number.isFinite(item.minutes) && item.minutes >= 1 && item.minutes <= 60),
    drafts: validEntries(section.drafts, ([id, draft]) =>
      (lessonId.test(id) || documentId.test(id) || id === 'diagnostic') && text(draft)),
    diagnostic: section.diagnostic === null || (object(section.diagnostic)
      && between(section.diagnostic.spell, 0, spellingQuestions)
      && between(section.diagnostic.grammar, 0, diagnosticQuestions - spellingQuestions)
      && section.diagnostic.recommended === recommendedLevel(section.diagnostic.spell, section.diagnostic.grammar)
      && date(section.diagnostic.date)),
    diagnosticAttempt: schema === 1 || validAttempt(section.diagnosticAttempt),
    imports: validList(section.imports, item => Object.keys(item).length === 2
      && [item.lot, item.cyr].every(word => text(word) && word.length > 0 && word.length <= 200))
      && section.imports.length <= 10000,
    letter: validEntries(section.letter, ([char, count]) =>
      Array.from(char).length === 1 && between(count, 1, Number.MAX_SAFE_INTEGER)),
    pos: Array.isArray(section.pos) && section.pos.length === 3
      && between(section.pos[0], 1, 20) && between(section.pos[1], 1, 10) && between(section.pos[2], 0, 9),
  };
  const broken = Object.keys(checks).find(field => !checks[field]);
  if (broken) throw new ProgressError('Повреждён раздел ' + broken + ' в профиле «' + name + '».');
  const clean = Object.fromEntries(Object.keys(checks).map(field => [field, section[field]]));
  clean.diagnosticAttempt = schema === 1 ? null : clean.diagnosticAttempt;
  return clean;
}

function parseProgress(raw) {
  let saved;
  try {
    saved = JSON.parse(raw);
  } catch {
    throw new ProgressError('Файл не содержит корректный JSON.');
  }
  if (!object(saved) || ![1, 2].includes(saved.schema) || !scripts.includes(saved.script)) {
    throw new ProgressError('Несовместимый формат резервной копии.');
  }
  return {
    schema: 2,
    script: saved.script,
    lot: validateSection(saved.lot, 'Латиница', saved.schema),
    cyr: validateSection(saved.cyr, 'Кириллица', saved.schema),
  };
}

let state = initial();
let pendingProgress = Promise.resolve();
let memoryOnly = !navigator.locks;
const memoryNotice = 'Сохранение в браузере недоступно. Экспортируйте резервную копию перед закрытием.';
const damagedNotice = 'Сохранённые данные повреждены. Откройте «Печать и данные» и восстановите резервную копию.';
const conflictNotice = 'Данные изменились в другой вкладке. Откройте раздел снова перед повторной записью.';

function showStorageNotice(message, unsavedText) {
  const notice = $('#storage');
  notice.textContent = message;
  notice.classList.toggle('hide', !message);
  if (unsavedText !== undefined) {
    const button = document.createElement('button');
    button.textContent = 'Скачать мой черновик';
    button.onclick = () => download('lingua-uz-unsaved-draft.txt', unsavedText, 'text/plain');
    notice.append(' ', button);
  }
}

function readStoredProgress() {
  try {
    return localStorage.getItem(progressKey) ?? localStorage.getItem(legacyProgressKey);
  } catch {
    memoryOnly = true;
    showStorageNotice(memoryNotice);
    return null;
  }
}

function storageSnapshot() {
  const raw = readStoredProgress();
  if (memoryOnly) return structuredClone(state);
  if (raw === null) return initial();
  try {
    return parseProgress(raw);
  } catch {
    throw new ProgressError(damagedNotice);
  }
}

function refreshProgress() {
  if (memoryOnly) return;
  try {
    state = storageSnapshot();
  } catch (error) {
    showStorageNotice(error.message);
  }
}

function initializeProgress() {
  const raw = readStoredProgress();
  if (memoryOnly) showStorageNotice(memoryNotice);
  if (raw === null) return;
  try {
    state = parseProgress(raw);
  } catch {
    showStorageNotice(damagedNotice);
  }
}

function withProgressLock(action) {
  const result = pendingProgress.then(() =>
    memoryOnly ? action() : navigator.locks.request(progressKey, action));
  pendingProgress = result.catch(() => {});
  return result;
}

function commitProgress(next) {
  if (!memoryOnly) localStorage.setItem(progressKey, JSON.stringify(next));
  state = next;
}

async function updateProgress(change, unsavedText) {
  try {
    await withProgressLock(() => {
      const next = memoryOnly ? structuredClone(state) : storageSnapshot();
      change(next);
      try {
        commitProgress(next);
      } catch {
        // Keep the edit available for export if quota or browser permissions change.
        memoryOnly = true;
        state = next;
        showStorageNotice(memoryNotice);
      }
    });
    return true;
  } catch (error) {
    showStorageNotice(error instanceof ProgressError ? error.message : memoryNotice, unsavedText);
    return false;
  }
}

function updateSection(change, { side = script, unsavedText } = {}) {
  return updateProgress(profile => change(profile[side]), unsavedText);
}

function bindDraft(input, id, onInput) {
  const side = script;
  let last = S().drafts[id] ?? '';
  input.oninput = () => {
    const expected = last;
    const value = input.value;
    last = value;
    onInput?.();
    return updateSection(section => {
      const current = section.drafts[id] ?? '';
      if (current !== expected && current !== value) throw new ProgressError(conflictNotice);
      section.drafts[id] = value;
    }, { side, unsavedText: value });
  };
}

function profileVersion() {
  if (!memoryOnly) {
    const raw = readStoredProgress();
    if (!memoryOnly) return raw;
  }
  return JSON.stringify(state);
}

async function replaceProgress(imported, version) {
  return withProgressLock(() => {
    if (profileVersion() !== version) throw new ProgressError(conflictNotice);
    try {
      commitProgress(imported);
    } catch {
      throw new ProgressError('Браузер не сохранил резервную копию. Текущие данные сохранены.');
    }
  });
}

initializeProgress();
