# ENGLISH 2.1 — Daily Life & Essential Vocabulary

Release: LINGUA STUDIO MASTER 1.8, continuing International Foundation 2.0 and AV 2.0.1. This is an original A1-oriented course, not an official Cambridge, Oxford, British Council or IELTS course. The 4,000-word program is a target; only 400 distinct teaching entries are prepared in the two integrated volumes. These are author-selected words/word forms rather than a verified frequency list or a copy of 4000 Essential English Words. British spelling is the default.

## Start
Extract the full English ZIP or MASTER 1.8. Open `English-International-2.1-Daily-Life.html` (in the master, use `START-1.8.html`). Daily Life 2.1 = level 02; Audio · Level 02 = separate Listening, Speaking, Spelling labs; Final checkpoint = 20 unseen questions. Foundation 2.0 and Audio & Speech Studio 2.0.1 remain available in the same application. Use the full extracted archive for relative PDF links. The standalone HTML includes the audio data and can be used offline. Live audio libraries require internet access. To use microphone, allow access; if local file permissions block it, serve the folder on localhost in your own environment. A microphone is not required for other exercises.

## New materials
- Level 02: 100 pages (10 units × 10 pages), 200 unique teaching entries, 200 bilingual vocabulary examples, 10 reading texts, 10 listening passages, 30 grammar questions, 10 writing tasks, 10 speaking prompts, 10 Feynman prompts, separate 10-page answers.
- Level 02 AV: 30 practice pages, 10 dialogues, 30 comprehension questions, 200 spelling prompts, separate 10-page key.
- Independent checkpoint: 20 items, 4 pages plus 2-page key. Training target 16/20, not an exam certification.
- 220 new MP3 clips: 200 words, 10 integrated passages, 10 dialogues. The audio is locally synthesized (eSpeak UK/US; normalized for words and dialogue segments), not a human recording. A system voice selector and original links to six online resources remain available; online playback not tested here.

## Daily sequence
15 min receptive practice, 15 min productive practice, 15 min language focus, 15 min fluency (adapt the schedule). Finish each unit's reading, listening, grammar, recall, speaking and two writing drafts; explain the rule in your own words. Mastery requires >=16/20 last correct vocabulary responses, >=6/7 correct objective tasks, a draft, revision, explanation and speaking self-check. This is a workflow completion gate, not validated language proficiency. Free-text and oral quality require human or external assessment. Exact target-answer checking may reject valid paraphrases. Spelling practice checks the target orthography, not a comprehensive dictionary; capitalization is not graded by the current normalizer.

## Preservation / data
Level 01 keys retained. Level 02 learning, AV and final checkpoint each have separate localStorage profiles. Export the Level 01 Foundation and AV profiles and Level 02 Foundation and AV profiles individually before changing files/browser. Final checkpoint stores the last completed score locally but does not currently have its own backup export. A new file URL can receive separate storage in some browsers. No automatic migration of actual user browser data. No server, AI grading or upload of microphone recordings. Save recordings manually. Real microphone, online sources and Windows local-file storage were not tested in this environment; localhost navigation was blocked, so Chromium tests used set_content and a localStorage shim.

## Source build
In the standalone ZIP, extract to a common root with `english21`, `english20`, and `english21-av` directories. Python dependencies: reportlab, PyMuPDF, Playwright (test), plus eSpeak, FFmpeg, DejaVu fonts. Run from any directory: `python english21/build_workbook.py`, `python english21/build_app.py`, `python english21/build_av_workbook.py`, `python english21/add_checkpoint.py`, `python english21/test.py`. In MASTER the historical dependency directories are named `01_RELEASES/ENGLISH-FOUNDATION-2.0` and `01_RELEASES/ENGLISH-FOUNDATION-2.0.1-AV`; copy them under the names above for rebuilding outside the original archive. No changes to historical originals. Rebuilding requires the relevant source files and audio synthesis tools.

Next: ENGLISH 2.2 — City, Services & Transport, 200 more distinct words, progressively longer texts, route instructions, service interactions, integrated four-skill practice and a cumulative check of levels 1–3. Planned, not yet implemented.
