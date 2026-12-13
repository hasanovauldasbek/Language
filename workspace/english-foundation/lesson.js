"use strict";

(() => {
  const progress = firstDayProgress;
  const panel = document.getElementById("activity");
  const route = document.getElementById("route");
  const notice = document.getElementById("storage-notice");
  const reviewDate = new Intl.DateTimeFormat("ru", { dateStyle: "long", timeStyle: "short" });
  const stages = [
    ["baseline", "Стартовая проба"],
    ["reading", "Чтение и форма глагола"],
    ["listening", "Аудирование"],
    ["practice", "Письменная практика"],
    ["immediate", "Итоговая проба"],
    ["summary", "Результаты"],
    ["review", "Через неделю"],
  ];
  const training = ["baseline", "reading", "listening", "practice", "immediate"];
  const prompts = {
    baseline: {
      title: "Стартовая проба",
      instruction: "Нора приглашает вас на первое занятие. Ответьте ей в 2–4 коротких предложениях. Представьтесь, напишите, где или что вы изучаете, и подтвердите время встречи.",
      message: "Hi! I’m Nora. Let’s meet at ten. Where do you study English?",
      button: "Сохранить стартовую пробу",
    },
    immediate: {
      title: "Итоговая проба",
      instruction: "Роза предлагает встретиться перед уроком. Ответьте ей в 2–4 предложениях. Представьтесь, напишите, чем вы занимаетесь или что изучаете, и подтвердите время встречи.",
      message: "Let’s meet at eleven. I’m Rosa from English class. What do you do or study?",
      button: "Завершить занятие",
    },
    review: {
      title: "Задание через неделю",
      instruction: "Вы впервые помогаете в городской библиотеке. Ответьте координатору в 2–4 предложениях. Представьтесь, напишите, где вы работаете или что изучаете, и подтвердите время встречи.",
      message: "Hi! I’m Samira from the library. Can you come at eight? Tell me a little about yourself.",
      button: "Сохранить отложенную пробу",
    },
  };
  const rubric = [
    ["Выполнение задачи", "2 — есть имя, занятие и верное время. 1 — есть одна или две детали. 0 — ни одной."],
    ["Понятность", "2 — сообщение понятно при первом чтении. 1 — часть смысла приходится угадывать. 0 — смысл неясен."],
    ["Форма глагола", "2 — базовая форма после I. 1 — форма ошибочна, смысл ясен. 0 — такой фразы нет."],
    ["Самостоятельность", "2 — написал сам. 1 — использовал образец и изменил его. 0 — в основном переписал готовый ответ."],
  ];
  const reading = "My name is Sam. I live in Tashkent. I work in an office. I study English every day. My friend helps me read and write.";
  const audioSource = "../../01_RELEASES/ENGLISH-FOUNDATION-2.0.1-AV/audio/dialogue-01.mp3";
  const quizText = {
    reading: {
      title: "Прочитайте и представьтесь",
      step: "Занятие 1 из 3",
      next: "listening",
      nextLabel: "К аудированию",
      questions: ["Where does Sam work?", "I ___ English."],
      hints: [
        "Sam работает в офисе. Найдите в тексте фразу «I work in an office».",
        "После I используйте study. Форма studies подходит после he или she.",
      ],
    },
    listening: {
      title: "Поймите короткий разговор",
      step: "Занятие 2 из 3",
      next: "practice",
      nextLabel: "К письменной практике",
      questions: ["Where does Ben study?", "When will they meet?"],
      hints: [
        "Бен занимается дома. Услышьте «I study English at home».",
        "Они встречаются в девять. Майя говорит «Let us meet at nine».",
      ],
    },
  };

  let active;
  let timer;

  function reviewReady() {
    const due = progress.dueDate();
    return due !== null && Date.now() >= due;
  }

  function done(activity) {
    return progress.passed(activity) || (activity === "baseline" && progress.skipped());
  }

  function canOpen(activity) {
    const index = training.indexOf(activity);
    if (index >= 0) return training.slice(0, index).every(done);
    return training.every(done) && (activity === "summary" || activity === "review" && reviewReady());
  }

  function nextActivity() {
    return training.find(activity => !done(activity)) || "summary";
  }

  function showStorageState() {
    const message = !progress.isAvailable()
      ? "Браузер не смог сохранить данные. Скачайте резервную копию перед закрытием вкладки."
      : progress.hasUnreadable() ? "Часть сохранённых данных не удалось прочитать. Проверьте резервную копию." : "";
    notice.hidden = !message;
    if (notice.textContent !== message) notice.textContent = message;
  }

  function updateRoute() {
    route.innerHTML = `<h2>Маршрут</h2><ul class="route-list">${stages.map(([id, label]) => {
      const status = id === "baseline" && progress.skipped() ? "Пропущена"
        : done(id) ? "Готово"
        : id === "review" && canOpen(id) ? "Доступно"
        : id === "review" && progress.dueDate() !== null ? "Ожидание" : "";
      const title = `<span>${label}</span>${status ? `<small>${status}</small>` : ""}`;
      if (canOpen(id)) return `<li><a href="#${id}" ${id === active ? 'aria-current="step"' : ""}>${title}</a></li>`;
      return `<li><span>${title}</span></li>`;
    }).join("")}</ul>`;
  }

  function title(name, step) {
    return `${step ? `<p class="eyebrow">${step}</p>` : ""}<h2 id="activity-heading" tabindex="-1">${name}</h2>`;
  }

  function clockCheck() {
    if (active === "summary" || (active === "review" && !reviewReady())) {
      show(active);
      return;
    }
    const focusedLink = route.contains(document.activeElement);
    if (!focusedLink) updateRoute();
  }

  function scheduleReview() {
    clearTimeout(timer);
    const due = progress.dueDate();
    if (due === null) return;
    const remaining = due - Date.now();
    if (remaining > 0) timer = setTimeout(clockCheck, remaining);
  }

  function go(activity, focus = true) {
    const target = canOpen(activity) ? activity : nextActivity();
    history.replaceState(null, "", `#${target}`);
    show(target, focus);
  }

  function show(activity, focus = false) {
    progress.refresh();
    active = canOpen(activity) ? activity : nextActivity();
    if (active === "summary") renderSummary();
    else if (Object.hasOwn(quizText, active)) renderQuiz(active);
    else if (active === "practice") renderWrittenPractice();
    else renderAssessment(active);
    panel.hidden = false;
    route.hidden = false;
    updateRoute();
    showStorageState();
    scheduleReview();
    if (focus) document.getElementById("activity-heading").focus();
  }

  function report(message, error = false) {
    const region = panel.querySelector(".feedback");
    region.dataset.error = error;
    region.textContent = message;
  }

  function save(activity, type, value, mode) {
    progress.save(activity, type, value, mode);
    showStorageState();
    if (type === "draft") {
      const stamp = panel.querySelector(".stamp");
      const message = progress.isAvailable() ? "Черновик сохранён в этом браузере." : "Черновик пока открыт в этой вкладке.";
      if (stamp && stamp.textContent !== message) stamp.textContent = message;
    }
  }

  function choiceQuestion(question, options, index) {
    return `<fieldset lang="en"><legend>${question}</legend>${options.map(option => (
      `<label class="option"><input type="radio" name="choice-${index}" value="${option}"> ${option}</label>`
    )).join("")}</fieldset>`;
  }

  function renderQuiz(activity) {
    const lesson = quizText[activity];
    const answersKey = progress.quiz[activity];
    const context = activity === "reading" ? `
      <blockquote class="example" lang="en">${reading}</blockquote>
      <p>После <b lang="en">I, you, we, they</b> употребляйте базовую форму глагола, например <b lang="en">I work</b> или <b lang="en">I study</b>.</p>
      <p lang="en">Say your name, city and what you study.</p>` : `
      <p>Послушайте Майю и Бена. Определите, где Бен занимается и когда они встретятся.</p>
      <audio controls preload="none" src="${audioSource}" aria-label="Разговор Майи и Бена"></audio>
      <p class="small muted">Запись с синтезированными голосами из Audio &amp; Speech Studio 2.0.1.</p>
      <details id="transcript"><summary>Прочитать расшифровку</summary>
        <div lang="en">
          <p><b>Maya</b> — Hi, I am Maya. What is your name?</p>
          <p><b>Ben</b> — My name is Ben. I study English at home.</p>
          <p><b>Maya</b> — Great! Let us meet at nine.</p>
          <p><b>Ben</b> — See you at nine.</p>
        </div>
        <p class="small"><a href="../../01_RELEASES/ENGLISH-FOUNDATION-2.0.1-AV/English-AV-Answer-Key-10p.pdf#page=1" target="_blank" rel="noopener">Ключ к записи · страница 1</a></p>
      </details>`;
    panel.innerHTML = `${title(lesson.title, lesson.step)}${context}
      <form id="answer-form" novalidate>
        ${lesson.questions.map((question, index) => choiceQuestion(question, answersKey[index].options, index)).join("")}
        <div class="actions">
          <button type="submit">Проверить ответы</button>
          <button type="button" class="secondary" id="next" ${done(activity) ? "" : "hidden"}>${lesson.nextLabel}</button>
        </div>
        <div class="feedback" role="status"></div>
      </form>`;
    const form = document.getElementById("answer-form");
    const lastAttempt = progress.attempts(activity).at(-1);
    const last = progress.drafts(activity)[0] || lastAttempt;
    if (last) {
      last.value.forEach((value, index) => { form.elements.namedItem(`choice-${index}`).value = value; });
    }
    const answers = () => [0, 1].map(index => form.elements.namedItem(`choice-${index}`).value);
    let mode = last?.mode;
    const audio = panel.querySelector("audio");
    const transcript = document.getElementById("transcript");
    const saveDraft = () => save(activity, "draft", answers(), mode);
    if (audio) {
      audio.addEventListener("error", () => report("Запись не загрузилась. Можно прочитать расшифровку и ответить по ней.", true));
      audio.addEventListener("playing", () => {
        if (mode) return;
        mode = "audio";
        saveDraft();
      });
      transcript.addEventListener("toggle", () => {
        if (!transcript.open || mode === "transcript") return;
        mode = "transcript";
        saveDraft();
      });
    }
    const feedback = response => {
      const mistakes = response.flatMap((answer, index) => answer === answersKey[index].correct ? [] : [lesson.hints[index]]);
      report(mistakes.length ? mistakes.join(" ") : "Оба ответа верны. Можно перейти к следующему занятию.", mistakes.length > 0);
    };
    if (lastAttempt && answers().every((answer, index) => answer === lastAttempt.value[index])) feedback(lastAttempt.value);
    form.addEventListener("change", saveDraft);
    form.addEventListener("submit", event => {
      event.preventDefault();
      const response = answers();
      if (response.includes("")) {
        report("Выберите ответ на каждый вопрос.", true);
        form.elements.namedItem(`choice-${response.indexOf("")}`)[0].focus();
        return;
      }
      if (transcript?.open) mode = "transcript";
      save(activity, "attempt", response, mode);
      feedback(response);
      updateRoute();
      document.getElementById("next").hidden = !done(activity);
    });
    document.getElementById("next").addEventListener("click", () => go(lesson.next));
  }

  function renderWrittenPractice() {
    const activity = "practice";
    panel.innerHTML = `${title("Подтвердите встречу", "Занятие 3 из 3")}
      <p>Представьтесь новому знакомому из разговора в 2–4 коротких предложениях. Напишите, что изучаете, и подтвердите время встречи.</p>
      <details><summary>Посмотреть пример сообщения</summary>
        <blockquote class="example" lang="en">Hi Maya, my name is Ali. I study English at home. See you at nine.</blockquote>
      </details>
      <form id="response-form" novalidate>
        <label for="response">Ваше сообщение</label>
        <textarea id="response" rows="4" maxlength="${progress.MAX_TEXT}" lang="en" spellcheck="false"></textarea>
        <p class="stamp" aria-live="polite"></p>
        <p class="small">Проверьте, что сообщение содержит имя, фразу с <span lang="en">I</span> и верное время из разговора. После <span lang="en">I</span> используйте базовую форму глагола.</p>
        <label class="check"><input type="checkbox" id="confirmed"> Я сверил сообщение с критериями</label>
        <div class="feedback" role="status"></div>
        <div class="actions"><button type="submit">К итоговой пробе</button></div>
      </form>`;
    bindWriting(activity, () => go("immediate"));
  }

  function renderAssessment(activity) {
    const prompt = prompts[activity];
    const existing = progress.attempts(activity)[0];
    if (existing || (activity === "baseline" && progress.skipped())) {
      panel.innerHTML = `${title(prompt.title)}
        <p>${existing ? "Ответ уже сохранён." : "Стартовая проба пропущена."}</p>
        <div class="actions"><button type="button" id="resume">Продолжить маршрут</button></div>`;
      document.getElementById("resume").addEventListener("click", () => go(nextActivity()));
      return;
    }
    panel.innerHTML = `${title(prompt.title)}
      ${activity === "baseline" ? `<p>Короткая проба поможет сравнить ответы до и после занятия.</p>
        <button type="button" class="secondary skip-probe" id="skip">Пропустить пробу</button>` : ""}
      <p>${prompt.instruction} Напишите ответ самостоятельно, затем отметьте результат по четырём критериям.</p>
      <blockquote class="example" lang="en">${prompt.message}</blockquote>
      <form id="response-form" novalidate>
        <label for="response">Ваш ответ</label>
        <textarea id="response" rows="4" maxlength="${progress.MAX_TEXT}" lang="en" spellcheck="false"></textarea>
        <p class="stamp" aria-live="polite"></p>
        <fieldset class="rubric"><legend>Самооценка</legend>
          ${rubric.map(([name, description], index) => `
            <div>
              <label for="rating-${index}">${name}</label>
              <select id="rating-${index}" aria-describedby="criterion-${index}">
                <option value="">Выберите балл</option><option value="0">0</option>
                <option value="1">1</option><option value="2">2</option>
              </select>
              <span class="small" id="criterion-${index}">${description}</span>
            </div>`).join("")}
        </fieldset>
        <div class="feedback" role="status"></div>
        <div class="actions"><button type="submit">${prompt.button}</button></div>
      </form>`;
    bindWriting(activity, () => go(activity === "baseline" ? "reading" : "summary"));
    if (activity === "baseline") document.getElementById("skip").addEventListener("click", () => {
      save("baseline", "skip", null);
      go("reading");
    });
  }

  function bindWriting(activity, onSave) {
    const form = document.getElementById("response-form");
    const input = document.getElementById("response");
    const confirmed = document.getElementById("confirmed");
    const ratings = [...form.querySelectorAll("select")];
    const read = () => confirmed ? { text: input.value, checked: confirmed.checked } : {
      text: input.value, ratings: ratings.map(select => select.value === "" ? null : Number(select.value)),
    };
    const populate = values => {
      input.value = values.text;
      if (confirmed) confirmed.checked = values.checked;
      else ratings.forEach((select, index) => { select.value = values.ratings[index] ?? ""; });
    };
    const drafts = progress.drafts(activity);
    const current = drafts[0] || progress.attempts(activity).at(-1);
    if (current) populate(current.value);
    const older = drafts.slice(1).filter(record => record.value.text && record.value.text !== input.value);
    if (older.length) {
      const details = document.createElement("details");
      const summary = document.createElement("summary");
      summary.textContent = "Другие сохранённые черновики";
      details.append(summary);
      for (const [index, draft] of older.entries()) {
        const choice = document.createElement("button");
        choice.type = "button";
        choice.className = "secondary";
        choice.textContent = `Открыть черновик ${index + 1} · ${reviewDate.format(draft.at)}`;
        choice.addEventListener("click", () => {
          populate(draft.value);
          save(activity, "draft", read());
          input.focus();
        });
        const excerpt = document.createElement("p");
        excerpt.className = "small saved-answer";
        excerpt.textContent = draft.value.text;
        details.append(excerpt, choice);
      }
      input.after(details);
    }
    form.addEventListener("input", event => {
      if (activity === "review" && !reviewReady()) return go("summary");
      if (event.target === input) {
        if (confirmed) confirmed.checked = false;
        ratings.forEach(select => { select.value = ""; });
      }
      save(activity, "draft", read());
    });
    form.addEventListener("submit", event => {
      event.preventDefault();
      progress.refresh();
      if (activity === "review" && !reviewReady()) return go("summary");
      if (activity !== "practice" && done(activity)) return go(nextActivity());
      const value = read();
      if (!progress.hasWritingSample(value.text)) {
        report("Напишите 2–4 коротких предложения. Разделяйте их знаками препинания или переносами строк.", true);
        input.focus();
        return;
      }
      if (confirmed && !value.checked) {
        report("Сверьте сообщение с критериями, затем отметьте самопроверку.", true);
        confirmed.focus();
        return;
      }
      if (!confirmed && value.ratings.includes(null)) {
        report("Выберите балл по каждому критерию самооценки.", true);
        ratings[value.ratings.indexOf(null)].focus();
        return;
      }
      save(activity, "attempt", value);
      onSave();
    });
  }

  function renderSummary() {
    const due = progress.dueDate();
    const review = reviewReady() ? progress.attempts("review")[0] : undefined;
    const results = [
      ["На входе", progress.attempts("baseline")[0]],
      ["После занятия", progress.attempts("immediate")[0]],
      ["Через неделю", review],
    ];
    const listening = progress.attempts("listening").find(record => progress.correctAnswers("listening", record.value) === 2);
    const listeningNote = listening?.mode === "transcript" ? "Разговор выполнен с расшифровкой."
      : listening?.mode === "audio" ? "Запись была воспроизведена во время задания."
        : "Ответы на вопросы о разговоре сохранены.";
    const quizResults = [["reading", "Чтение и форма глагола"], ["listening", "Вопросы о разговоре"]];
    panel.innerHTML = `${title("Занятие завершено")}
      <h3>Ответы на вопросы</h3>
      <ul class="result-list">${quizResults.map(([activity, label]) => {
        const attempts = progress.attempts(activity);
        const first = progress.correctAnswers(activity, attempts[0].value);
        const last = progress.correctAnswers(activity, attempts.at(-1).value);
        const total = progress.quiz[activity].length;
        return `<li><span>${label}</span><strong>${first}/${total} сначала${attempts.length > 1 ? ` · ${last}/${total} в последней попытке` : ""}</strong></li>`;
      }).join("")}</ul>
      <p class="small">${listeningNote}</p>
      <h3>Самооценка письменных проб</h3>
      <ul class="result-list">${results.map(([label, record], index) => {
        const state = record ? `${record.value.ratings.reduce((sum, rating) => sum + rating, 0)} из 8`
          : index === 0 && progress.skipped() ? "Пропущена" : reviewReady() ? "Доступна" : "Ожидается";
        return `<li><span>${label}</span><strong>${state}</strong></li>`;
      }).join("")}</ul>
      <p class="small">Это ваши оценки по одной рубрике. Они показывают, как вы справились с этими заданиями.</p>
      ${review ? "<p>Результат через неделю сохранён.</p>"
        : reviewReady() ? `<p>Новое сообщение проверит, можете ли вы подтвердить встречу спустя неделю.</p>
          <button type="button" id="open-review">Открыть задание через неделю</button>`
        : `<p>Новое сообщение откроется <time datetime="${new Date(due).toISOString()}">${reviewDate.format(due)}</time>,
          через семь дней после завершения. Вам предстоит ответить в новой ситуации.</p>`}
      <div id="saved-answers"></div>`;
    const button = document.getElementById("open-review");
    if (button) button.addEventListener("click", () => go("review"));
    const answers = document.getElementById("saved-answers");
    for (const [label, record] of results) {
      if (!record) continue;
      const details = document.createElement("details");
      const summary = document.createElement("summary");
      summary.textContent = `Ваш ответ — ${label.toLowerCase()}`;
      const answer = document.createElement("p");
      answer.lang = "en";
      answer.className = "saved-answer";
      answer.textContent = record.value.text;
      const scores = document.createElement("dl");
      scores.className = "saved-scores";
      rubric.forEach(([name], index) => {
        const criterion = document.createElement("dt");
        const score = document.createElement("dd");
        criterion.textContent = name;
        score.textContent = `${record.value.ratings[index]} из 2`;
        scores.append(criterion, score);
      });
      details.append(summary, answer, scores);
      answers.append(details);
    }
  }

  const backup = document.getElementById("backup");
  const backupStatus = document.getElementById("backup-status");
  backup.hidden = false;
  document.getElementById("export").addEventListener("click", () => {
    const data = new Blob([progress.exportProgress()], { type: "application/json" });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(data);
    link.download = "lingua-my-first-day-progress.json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
  });
  document.getElementById("import").addEventListener("change", async event => {
    const { files } = event.target;
    if (!files.length) return;
    try {
      if (files[0].size > progress.MAX_BACKUP) throw new Error("Файл копии слишком велик.");
      progress.importProgress(await files[0].text());
      backupStatus.textContent = "Прогресс из копии добавлен.";
      go(nextActivity(), false);
    } catch (error) {
      backupStatus.textContent = error instanceof SyntaxError
        ? "Файл не является корректной резервной копией."
        : error instanceof DOMException ? "Браузер не смог сохранить импорт. Попробуйте открыть урок в браузере с доступным хранилищем." : error.message;
    } finally {
      event.target.value = "";
    }
  });

  function hashActivity() {
    const hash = window.location.hash.slice(1);
    return stages.some(([id]) => id === hash) ? hash : null;
  }

  window.addEventListener("hashchange", () => {
    const requested = hashActivity();
    if (requested) go(requested);
  });
  window.addEventListener("storage", event => {
    if (!progress.belongs(event.key)) return;
    progress.refresh();
    clockCheck();
    showStorageState();
    scheduleReview();
  });
  document.addEventListener("visibilitychange", () => {
    if (document.visibilityState === "visible") {
      progress.refresh();
      progress.flush();
      showStorageState();
      clockCheck();
      scheduleReview();
    }
  });
  const requested = hashActivity();
  if (requested) go(requested, false);
  else show(nextActivity());
})();
