# ENGLISH 2.4 — Everyday Grammar Intelligence
Release MASTER 1.11. Independent integrated A2-oriented learning programme, informed by British Council A1–A2 Grammar and Cambridge English Grammar Today. Not an official course or certified CEFR/IELTS examination.

## Start
Extract the English bundle; open START.html, or START-1.11.html in the master archive. Select Everyday Grammar 2.4 (integrated Level 05), Grammar Intelligence · Deep Lab (six views), Audio · Level 05 (Listening/Speaking/Spelling), Exam · Levels 01–05. Previous four integrated levels remain accessible. Before moving or replacing an HTML file, export each previous profile; browser storage may depend on the file location. Keep the PDF files beside the app. Offline MP3 data are embedded; the separate audio folder contains the same new clips.

## New materials
- 100-page integrated workbook, 10-page key, 30-page audio/speech/spelling workbook, 10-page key; 40-page grammar lab and 10-page key; 16-page cumulative exam and 8-page key: 224 A4 pages (186 learner pages, 38 answer pages).
- 200 author-selected entries with Russian translations and English examples (184 single-token, 16 multiword). Combined ledger: 1000 exact distinct entries (973 single-token, 27 multiword). Not unique lemmas, not a corpus frequency list or a reproduction of 4000 Essential English Words. Contextual meanings are deliberately selective.
- Ten integrated units, 40 additional contrast examples, 60 distinct lab choice tasks with feedback, 20 correction cases, 10 independent transfer tasks, separate 80-item cumulative assessment (60 retained + 20 new), minimum target 80% in each level group.
- Grammar lab measures first-attempt accuracy separately from latest correct answer; due reviews follow 1/3/7/14/30 days, immediate retry after error. Four self-rating criteria 0–2 each for transfer; free writing requires human judgment. Model comparison does not certify grammar. Separate profiles and JSON export/import preserve the old levels.
- 220 eSpeak synthetic GB/US MP3s (200 entries, 10 listening passages, 10 dialogues). Existing external library links, speed control, import and microphone functions retained. Not human-recorded audio. Actual external playback, real microphone, installed Windows voices, and printer not verified.

## Methodology references
- British Council A1–A2: https://learnenglish.britishcouncil.org/free-resources/grammar/a1-a2
- Cambridge determiners and nouns: https://dictionary.cambridge.org/grammar/british-grammar/determiners-and-types-of-noun
- Cambridge much/many/a lot of: https://dictionary.cambridge.org/uk/grammar/british-grammar/much-many-
- British Council few/little: https://learnenglish.britishcouncil.org/free-resources/grammar/a1-a2-grammar/quantifiers-few-a-few-little-a-bit
Original examples and tasks; no reproduction of commercial workbooks. References used as grammar guidance; no independent editorial review performed.

## Build & testing
Python, ReportLab, DejaVu installed fonts, PyMuPDF, eSpeak, FFmpeg, Chromium, Playwright. Keep ENGLISH-2.3-People-complete.zip and LINGUA-STUDIO-MASTER-1.10.zip next to english24/. Run build_workbook.py, build_app.py, build_av_workbook.py, build_deep.py, integrate.py, fast-test.py, package.py in that order. integrate.py runs once after rebuilding base HTML. test.py is an optional slower browser runner; its initial run timed out and is not counted. fast-test.py completed 303 checks using Chromium DOM events and emulated storage (localhost blocked); see test-results.txt. These are assertions/scenarios, not independent human review. Screenshots show simulated test progress, not the user's data. Local file storage, actual backup transfer, real external audio, real microphone and printing must be checked on the user's machine. No font files included.

## Next
ENGLISH 2.5 — Time, Events & Experience: 200 further lexical entries, Past Simple/Continuous, Present Perfect vs Past Simple, time expressions, narratives, dialogue and grammar revision; cumulative goal 1200 entries. MASTER 2.0 remains reserved for integration of all language academies.
