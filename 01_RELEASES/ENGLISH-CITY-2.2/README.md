# ENGLISH 2.2 — City, Services & Transport

Release: LINGUA STUDIO MASTER 1.9. An original integrated course, not an official Cambridge, Oxford, British Council or IELTS course. Target A1 with selected previews of more advanced structures. Level labels are planning targets, not CEFR certification.

## Start
Extract the ZIP, then open START.html (English package) or START-1.9.html (master). In the latest app choose City & Services 2.2, Audio · Level 03, or Exam · Levels 01–03. The first two levels remain in the same application. Export existing progress from your previous browser before changing the file location; profiles remain separate and use their original keys. The cumulative exam stores the most recent attempt in browser storage. It is not exported with the vocabulary profile. Print workbooks in A4, actual size; keep keys separate.

## Materials
- English-International-Level-03-100p.pdf: ten integrated ten-page units; reading, vocabulary, listening, grammar, handwriting, speaking, writing, review and self-explanation.
- English-Level-03-Answer-Key-10p.pdf: separate model answers and transcripts.
- English-Level-03-AV-Practice-30p.pdf and English-Level-03-AV-Key-10p.pdf: 10 listening dialogues, speaking, dictation and separate answers.
- English-Levels-01-03-Cumulative-Exam-8p.pdf and English-Levels-01-03-Cumulative-Key-4p.pdf: 40 independent multiple-choice questions (10/10/20). Suggested time 40 minutes; threshold 80% in EACH level (8/10, 8/10, 16/20). This is a knowledge checkpoint, not a comprehensive four-skills exam. Add an oral task and independent written work for teacher review.
- 200 distinct teaching entries not repeated as exact headwords in either previous 200-entry integrated list. 6 multiword entries are tracked as phrases, not single lemmas; the 4000 target remains a learning plan rather than a completed headword corpus. CSV includes translations and original examples. No publisher book content copied.
- 220 audio clips: 200 entries, 10 passages, 10 four-turn dialogues. eSpeak local synthesis (GB/US voices in dialogues), 48 kbps MP3; word/dialogue clips loudness-normalized. Not human recordings or verified native-speaker models. Official external library links from prior releases remain available. Own audio import, speed and loop remain supported. Actual microphone, external playback and Windows file:// storage not tested.

## Learning mechanics
Learn → active recall → reading/listening → grammar → speaking → draft/revision → self-explanation → mastery → scheduled review. The mastery check requires 16/20 correct most-recent recall responses, target objective answers and completed self-reported tasks. This is not proof of real communicative mastery. Alternative correct free answers may not be accepted; check against the key. Handwriting samples are print fonts; non-dominant hand optional. Speaking self-assessment is not automated pronunciation scoring. Examples for public services, prices, routes and procedures are fictional instructional scenarios, not legal or real travel guidance.

## Build and test
Python 3, reportlab, PyMuPDF, espeak, ffmpeg, DejaVu fonts installed locally; playwright and Chromium for tests. Keep the original ENGLISH-2.1-Daily-Life-complete.zip beside the english22 directory. Run from english22: `python build_workbook.py`, `python build_app.py`, `python build_av_workbook.py`, `python build_checkpoint.py`, `python test.py`. Do not run build_checkpoint.py twice without rebuilding the base app. Font files are not included. Test log describes actual verification method; storage was emulated, not verified on real Windows. Browser and PDF checks are not independent linguistic review.

## Next
ENGLISH 2.3 People, Communication & Plans: 200 further entries, present continuous, going to, invitations, arrangements and longer listening/speaking tasks. Prioritize headword/phrase ledger, variant answer handling and authentic licensed audio.
