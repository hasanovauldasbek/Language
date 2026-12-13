"use strict";

const firstDayProgress = (() => {
  const FORMAT = "lingua.foundation.my-first-day";
  const VERSION = 1;
  const PREFIX = `${FORMAT}.v${VERSION}.`;
  const WEEK = 7 * 24 * 60 * 60 * 1000;
  const MAX_TEXT = 1200;
  const MAX_BACKUP = 4 * 1024 * 1024;
  const writtenActivities = ["baseline", "practice", "immediate", "review"];
  const activities = ["baseline", "reading", "listening", "practice", "immediate", "review"];
  const quiz = {
    reading: [
      { options: ["at school", "in an office", "at home"], correct: "in an office" },
      { options: ["study", "studies"], correct: "study" },
    ],
    listening: [
      { options: ["at school", "in an office", "at home"], correct: "at home" },
      { options: ["at ten", "at nine", "at eleven"], correct: "at nine" },
    ],
  };
  const records = new Map();
  const pending = new Map();
  const draftIds = new Map();
  let storageProblem = false;
  let unreadable = false;

  function newId() {
    const bytes = crypto.getRandomValues(new Uint8Array(16));
    return [...bytes].map(byte => byte.toString(16).padStart(2, "0")).join("");
  }

  function hasWritingSample(text) {
    const segments = text.trim().split(/[.!?]+(?=\s|$)|\r?\n/);
    const sentences = segments.filter(part => (part.match(/[A-Za-z]+(?:['’\-][A-Za-z]+)*/g) || []).length >= 2);
    return sentences.length >= 2 && sentences.length <= 4;
  }

  function validRecord(record) {
    if (!record || typeof record.id !== "string" || !/^[0-9a-f]{32}$/.test(record.id) ||
        !Number.isSafeInteger(record.at) || record.at < 0 || record.at > 8e15 ||
        !Number.isSafeInteger(record.revision) || record.revision < 1) return false;

    const { activity, type, value, mode } = record;
    if (type !== "draft" && record.revision !== 1) return false;
    if (mode !== undefined && (activity !== "listening" || !["audio", "transcript"].includes(mode))) return false;
    if (type === "skip") return activity === "baseline" && value === null;
    if (type !== "draft" && type !== "attempt") return false;
    if (Object.hasOwn(quiz, activity)) {
      return Array.isArray(value) && value.length === 2 && quiz[activity].every(
        ({ options }, index) => options.includes(value[index]) || (type === "draft" && value[index] === ""),
      );
    }
    if (!writtenActivities.includes(activity) || !value || typeof value.text !== "string" ||
        value.text.length > MAX_TEXT || (type === "attempt" && !hasWritingSample(value.text))) return false;
    if (activity === "practice") {
      return typeof value.checked === "boolean" && (type === "draft" || value.checked);
    }
    return Array.isArray(value.ratings) && value.ratings.length === 4 && value.ratings.every(
      rating => [0, 1, 2].includes(rating) || (type === "draft" && rating === null),
    );
  }

  function addRecords(items) {
    for (const record of items) {
      const previous = records.get(record.id);
      if (!previous || record.revision > previous.revision) {
        records.set(record.id, record);
      }
    }
  }

  function refresh() {
    unreadable = false;
    try {
      for (const key of Object.keys(localStorage)) {
        if (!key.startsWith(PREFIX)) continue;
        try {
          const raw = JSON.parse(localStorage.getItem(key));
          const items = key.startsWith(`${PREFIX}import.`) ? raw : [raw];
          if (!Array.isArray(items) || !items.every(validRecord)) {
            unreadable = true;
            continue;
          }
          addRecords(items);
        } catch {
          unreadable = true;
        }
      }
    } catch {
      storageProblem = true;
    }
  }

  function flush() {
    try {
      if (storageProblem && !pending.size) {
        const key = `${PREFIX}probe.${newId()}`;
        localStorage.setItem(key, "null");
        localStorage.removeItem(key);
      }
      for (const [key, value] of pending) {
        localStorage.setItem(key, value);
        pending.delete(key);
      }
      storageProblem = false;
    } catch {
      storageProblem = true;
    }
  }

  function save(activity, type, value, mode) {
    if (type === "draft" && !draftIds.has(activity)) draftIds.set(activity, newId());
    const id = type === "draft" ? draftIds.get(activity) : newId();
    const previous = records.get(id);
    const record = { id, activity, type, value, mode, at: Date.now(), revision: (previous?.revision || 0) + 1 };
    if (!validRecord(record)) throw new Error("Invalid lesson record");
    addRecords([record]);
    pending.set(PREFIX + id, JSON.stringify(record));
    flush();
  }

  function selected(activity, type) {
    return [...records.values()].filter(record => record.activity === activity && record.type === type);
  }

  function chronological(a, b) {
    return a.at - b.at || a.id.localeCompare(b.id);
  }

  function attempts(activity) {
    return selected(activity, "attempt").sort(chronological);
  }

  function drafts(activity) {
    const ownId = draftIds.get(activity);
    return selected(activity, "draft").sort((a, b) => (
      b.at - a.at || Number(b.id === ownId) - Number(a.id === ownId) || chronological(b, a)
    ));
  }

  function isCompletion(record) {
    const { activity, type, value } = record;
    if (type === "skip") return activity === "baseline";
    return type === "attempt" && (!Object.hasOwn(quiz, activity) || correctAnswers(activity, value) === quiz[activity].length);
  }

  function correctAnswers(activity, value) {
    return quiz[activity].filter(({ correct }, index) => value[index] === correct).length;
  }

  function passed(activity) {
    return attempts(activity).some(isCompletion);
  }

  function dueDate() {
    const completion = attempts("immediate")[0];
    return completion ? completion.at + WEEK : null;
  }

  function exportProgress() {
    refresh();
    return JSON.stringify({ format: FORMAT, version: VERSION, records: [...records.values()] }, null, 2);
  }

  function importProgress(text) {
    const copy = JSON.parse(text);
    if (copy?.format !== FORMAT || copy.version !== VERSION || !Array.isArray(copy.records) ||
        !copy.records.every(validRecord)) throw new Error("Выберите копию урока My first day.");

    const ids = new Set(copy.records.map(record => record.id));
    if (ids.size !== copy.records.length) throw new Error("В копии повторяются записи.");
    refresh();
    const combined = new Map(records);
    const additions = [];
    for (const record of copy.records) {
      const old = records.get(record.id);
      if (old && (old.activity !== record.activity || old.type !== record.type ||
          (old.revision === record.revision && (old.at !== record.at || old.mode !== record.mode ||
            JSON.stringify(old.value) !== JSON.stringify(record.value))))) {
        throw new Error("В копии конфликтующие записи.");
      }
      if (!old || old.revision < record.revision) {
        additions.push(record);
        combined.set(record.id, record);
      }
    }
    const merged = [...combined.values()];
    const completed = new Set(merged.filter(isCompletion).map(record => record.activity));
    const completion = merged.filter(record => record.activity === "immediate" && isCompletion(record)).sort(chronological)[0];
    for (const record of additions) {
      if (!activities.slice(0, activities.indexOf(record.activity)).every(stage => completed.has(stage))) {
        throw new Error("В копии нет предыдущих этапов занятия.");
      }
      if (record.activity === "review" && record.at < completion.at + WEEK) {
        throw new Error("В копии есть отложенная попытка с неверной датой.");
      }
    }

    if (additions.length) {
      // Import all validated events in one write, leaving existing attempts untouched.
      localStorage.setItem(`${PREFIX}import.${newId()}`, JSON.stringify(additions));
      addRecords(additions);
      flush();
    }
  }

  refresh();
  storageProblem = true;
  flush();

  return {
    MAX_TEXT, MAX_BACKUP, quiz, hasWritingSample, correctAnswers, save, drafts, attempts, passed, dueDate, refresh, flush,
    exportProgress, importProgress,
    skipped: () => selected("baseline", "skip").length > 0,
    belongs: key => key === null || key.startsWith(PREFIX),
    isAvailable: () => !storageProblem,
    hasUnreadable: () => unreadable,
  };
})();
