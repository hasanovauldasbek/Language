# ENGLISH 2.3 — People, Communication & Plans

Release: LINGUA STUDIO MASTER 1.10. Independent integrated course inspired by the established international curriculum, not an official Cambridge, Oxford, British Council or IELTS course. Target A1–A2; not a certified CEFR assessment.

## Start
Extract the ZIP and open START.html (English package) or START-1.10.html (master). In the latest app select People & Plans 2.3, Audio · Level 04, or Exam · Levels 01–04. Earlier levels and their profiles remain available. Before changing the file location, export previous progress from your browser. Each level has independent backups; the cumulative exam stores its last attempt separately. Print at actual A4 size, keep answers separate.

## New materials
- Main workbook (100 pages), answer key (10), Listening/Speaking/Spelling practice (30), AV answer key (10), cumulative test (12), key (6): total 158 pages.
- 10 integrated units with 200 author-selected lexical entries, translations and examples, original texts, grammar, speaking, writing, revision, optional handwriting and Feynman self-explanation. Vocabulary-Ledger-800.csv tracks 800 exact distinct entries across four levels: 789 single-token and 11 multiword. These are not 800 unique lemmas, not a frequency rank or a copy of a commercial book. Level 04 has 5 multiword entries.
- 220 new local MP3: 200 entries, 10 listening passages, 10 four-turn dialogues. eSpeak GB/US synthesis, not human recordings. Retains prior online library links, speed control, loop, import, and microphone UI. Real external audio, physical microphone and Windows local storage are not verified.
- Selected explicit alternative spellings and short answers are accepted (e.g. neighbour/neighbor, organise/organize). Not a semantic evaluator; many valid answers may still require checking against the keys. No automatic expert pronunciation or IELTS band scoring.
- Cumulative test contains 60 items, 40 retained and 20 new. Threshold 80% in every group. This tests selected objective knowledge, not complete four-skill competence. Assess independent writing and speaking separately. All open task checkmarks are self-reported, not proficiency certification.

## Build and tests
Python 3, ReportLab, PyMuPDF, DejaVu fonts locally, eSpeak, FFmpeg, Playwright and Chromium. Keep ENGLISH-2.2-City-complete.zip and LINGUA-STUDIO-MASTER-1.9.zip beside english23/ to reproduce build and packaging. Run `python build_workbook.py`, `python build_app.py`, `python build_av_workbook.py`, `python build_checkpoint.py`, `python apply_variants.py`, `python test.py`, `python package.py`. The assessment builder should be executed only once after rebuilding the base app. Historical sources preserved in their releases. `prepare.py` records initial adaptation but is not necessary to rebuild. No font files distributed. Test log records actual checks; storage emulated, no real Windows, independent language editorial review or printer test.

## Next
ENGLISH 2.4 Everyday Grammar Intelligence — Level 05: 200 further entries, articles, countable and uncountable nouns, quantifiers, obligations, comparisons and systematic question formation.
