# ENGLISH ACADEMY 1.3 / LINGUA STUDIO 7.3

Release based on ENGLISH 1.2 (7.2) and MASTER 1.3. Historical files remain immutable. New master snapshot: 1.4.

## Start

Unzip the English package in a new directory and open `Lingua-Studio-7.3-English.html` in Chrome or Edge. Use «Данные четырёх уровней» to export or import progress. To move from 1.2, first export using the older application's «Данные трёх уровней», then import the JSON in the new one. Prior levels have independent localStorage keys. Copying an HTML file does not transfer real browser progress. When browser storage is blocked, export the JSON before closing.

The HTML app itself is standalone. Adjacent PDFs and CSV files in the package are needed for the relative links to printed materials. No API key or server is required. English audio in the new level uses optional system speech synthesis. Existing level 02 embedded audio remains unchanged.

## Curriculum

Level 04 includes 20 themes × 8 target entries = 160 distinct entries (word forms, collocations and patterns, not 160 distinct roots). Every entry has a Russian gloss, an original contextual example, a gap and a short usage note. The sequence includes five topics on morphology, six on collocations/prepositions, three on phrasal verbs, six on communicative/professional constructions. This is an original selected bank, not an empirically ranked list of collocations. Previous level 03 retains the separate TextBlob word-form frequency index and 200 active vocabulary items.

Main workbook: 100 pages, five per theme: rule and examples, recall and context, handwriting of first four expressions, independent draft and revision, answer key/model/self-explanation/mini-check. Supplement: 20 pages, one per theme: targeted error repair, explanation and handwriting of the other four expressions. `Diagnostic-Keys-04.txt` contains 40 independent choice questions and 20 targeted correction keys with explanations. Avoid opening the key before practice. The 40 mini-check items also appear in the app diagnosis: use diagnosis before the paper practice when a baseline is desired.

## Six new sections

- Level 04: study / recall / context / writing / completion. Completion requires 8/8 in both target-answer modes, draft, revision, explanation and explicit self-check. It is a lesson completion mark, not certification; other lessons can be opened for targeted practice.
- Phrase & Word Family Explorer: searchable bilingual bank, context, usage notes, links to lessons.
- Diagnostic: 40 two-choice questions with skip option, four grouped skill scores, topic recommendations and keys after completion. Scores are preliminary; 50% chance on a two-choice item, not a validated proficiency scale.
- Phrase Memory: practice of due entries, 1/3/7/14/30-day intervals and error log. Successful recognition alone does not imply mastery. Failed review resets interval and revokes the associated lesson pass.
- Error Clinic: 20 original sentences requiring targeted correction, feedback with rule, attempt tracking, link back to topic. Exact target checking (normalises whitespace, case, terminal punctuation); other correct phrasings require self-check.
- Backup: schema `lingua.en.bundle.v3` with foundation, phonetics, vocabulary and phrases; validation of all profiles before replacement, confirmation, v2/v1 and original foundation import without replacing newer profiles.

## Educational sources (consulted for methodology)

- Nation, I.S.P. Knowing a Word, Learning Vocabulary in Another Language: https://www.cambridge.org/core/books/abs/learning-vocabulary-in-another-language/knowing-a-word/A663820BEC148D495A5B56E923CE3C37
- Nation (2024), Re-Thinking the Principles of (Vocabulary) Learning and Their Applications: https://www.mdpi.com/2226-471X/9/5/160
- Cambridge English Grammar Today, Collocation: do or make? https://dictionary.cambridge.org/grammar/british-grammar/collocation-do-or-make
- Cambridge English Grammar Today, multi-word verbs: https://dictionary.cambridge.org/grammar/british-grammar/verbs-multi-word-verbs
- British Council, phrasal verbs: https://learnenglish.britishcouncil.org/english-levels/improve-your-english-level/phrasal-verbs-why-theyre-good-know-how-learn-them
- British Council, word order: https://learnenglish.britishcouncil.org/free-resources/grammar/c1/word-order-phrasal-verbs
- Learning English vocabulary from word cards: A research synthesis: https://pmc.ncbi.nlm.nih.gov/articles/PMC9485613/

These support the learning principles, not independent validation of this course. All examples are authored for the course. The target models use mainly British English; the recall/context checker accepts analyze alongside analyse.

## Build and tests

`python build_data.py` -> level4.json, Phrase-Bank-160.csv; `python build_pdf.py` and `python build_supplement.py` -> PDFs (ReportLab, system DejaVu Sans); `python build_app.py` -> HTML (reads previous 7.2 HTML and adds level 04 without removing the previous code). `python test_13.py` -> 93 checks (Chromium via Playwright, PyMuPDF). `regression/` includes adapted prior test scripts and actual outputs: 34 + 42 + 89 = 165 prior checks repeated on 7.3. Header/count expectations updated for the new version; old functional checks unchanged. Total 258 successful checks. Includes browser and data/PDF assertions, not 258 independent browser scenarios. Browser tests use set_content and simulated storage/download. Actual Windows file:// launch, storage persistence, print and TTS remain unverified. All 120 new pages checked for count and text bounds; selected pages visually inspected. Independent language-editor validation not performed. Free writing and handwriting are self- or externally assessed. Printed samples are not joined cursive. The 40 choice questions are instructional rather than CEFR-certified.

## Next planned release

ENGLISH 1.4 / LINGUA 7.4: Level 05, Basic Grammar, 100 pages; article and noun system, pronouns, agreement, modal verbs, basic word order and prepositions; diagnostic and grammar error taxonomy. Preserve every release and run regression tests before packaging.
