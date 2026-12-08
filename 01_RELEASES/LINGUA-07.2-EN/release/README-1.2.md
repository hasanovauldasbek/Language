# ENGLISH ACADEMY 1.2 / LINGUA STUDIO 7.2

## Launch
Extract the complete ZIP to a normal local folder. Open `Lingua-Studio-7.2-English.html` in Chrome or Edge. Keep all three PDFs and CSV files next to it. For the master snapshot, open `START-1.3.html`. The stand-alone HTML embeds all exercise data; linked PDFs and CSV files require the extracted package. Level 01 and Level 02 remain available.

## Educational scope
Level 03, Vocabulary Intelligence: 20 topics × 5 pages = 100 A4 pages; 200 distinct target words, contextual sentences and Russian sense cues, 200 recall items, 200 gap-fill items, 20 independent writing tasks, 20 Feynman prompts, model texts and keys. 30 separate diagnostic prompts: 20 context items and 10 meaning recognition items. This is an educational sample, not a standardised proficiency test. Exact target-word checking is intentional; alternative synonyms may be valid English but are not the specific target in these drills. Models and translations are author-written and not independently linguistically reviewed. The selected vocabulary has thematic progression, not a strict frequency order.

## Frequency data and attribution
Source: TextBlob 0.19.0 bundled `textblob/en/en-spelling.txt` (Pattern spelling data); its header attributes the source to public-domain Project Gutenberg books and frequency lists from Wiktionary and the British National Corpus; http://norvig.com/big.txt. See https://textblob.readthedocs.io/en/latest/quickstart.html (spelling correction), https://github.com/sloria/TextBlob and included TextBlob-LICENSE.txt. The distributed CSV is a sorted subset with original observed counts and a generated rank: descending count, alphabetical tie break. 29,157 source entries and 1,105,285 summed counts; 10,000 word forms in the explorer. Counts are from a mixed historical dataset, not comparable to official modern NGSL ranks; includes inflections, possible proper names, historical words and fragments. 191 of the 200 taught forms fall within this subset. Some variants are absent or below the cutoff. The full list is a reference catalogue, not 10,000 fully authored lessons, translations or definitions. Exact original source hash is stored in level3.json. Network DNS prevented downloading NGSL; do not relabel the fallback as NGSL. NGSL remains a future import target, subject to verified provenance and CC BY-SA 4.0 attribution. The pedagogical selections and example sentences are original.

## Learning mechanics
1. Study form, meaning, example and source rank; optional browser TTS for examples.
2. Retrieve the target from a Russian cue without viewing the answer.
3. Fill a contextual blank with the target, aided by a sense cue.
4. Draft a new text, compare with a model, revise, explain the rule in your own words.
5. Self-assess and pass only after 10/10 recall and 10/10 context plus written work and confirmation. This is a practice completion indicator, not automatic assessment of writing quality.
6. Review words after 1, 3, 7, 14, 30 days; failures reset the interval. Results are tracked per word and mode. Last answers and accumulated misses are stored. Open the vocabulary diagnostic for targeted recommendations. Lessons can be freely selected; Level 03 does not imply automatic certification of earlier levels.

## Storage
`lingua.en.vocabulary.v1` is separate from foundation and phonetics. Export all three profiles from Data of three levels. New `lingua.en.bundle.v2` validates all three before replacing; legacy `lingua.en.bundle.v1` restores 01–02 only, and `lingua.en.progress.v1` restores 01 only. Existing browser data is not embedded in release ZIP. Export from your old app before moving to a new file path. Use v1.2 export thereafter.

## Research sources
- New General Service List Project, NGSL 1.2: https://www.newgeneralservicelist.com/word-lists (reference for future corpus import, not embedded data).
- Nation, I. S. P. (2024). Re-Thinking the Principles of (Vocabulary) Learning and Their Applications. Languages 9(5), 160. https://www.mdpi.com/2226-471X/9/5/160
- Karatas et al. (2025). Improving second language vocabulary learning and retention by leveraging memory enhancement techniques. Language Teaching Research 29(1), 112–149. https://doi.org/10.1177/13621688211053525
- Review of laboratory studies of adult second language vocabulary training: https://www.cambridge.org/core/journals/studies-in-second-language-acquisition/article/abs/review-of-laboratory-studies-of-adult-second-language-vocabulary-training/18F0A5D1FFC829CE05931B2EEE83124A
The intervals and exact mastery criteria are product choices, not proven universal optima. No empirical efficacy trial of the app has been conducted.

## Build and test
`build_data.py` reads the bundled TextBlob data in the original build environment; adjust its path on another installation. `build_pdf.py` uses ReportLab + DejaVu fonts installed locally. `build_app.py` appends `vocabulary.js` to the unchanged historical HTML in `previous/`. The prebuilt HTML, JSON, CSV and PDF need no build. `test_12.py` (Playwright, Chromium, PyMuPDF) passes 89 checks. Previous 42 + 34 checks rerun against 7.2 via `regression/`; fixture files included. Total 165 checks including structural and PDF checks, not 165 distinct browser workflows. The test environment uses set_content and simulated localStorage/download; real Windows file:// persistence, system TTS, microphone and printer remain unverified. Visual inspection of representative pages and desktop app; all pages checked for text bounds and replacement characters. Handwriting samples use print fonts. Do not overwrite historical releases.

## Next
ENGLISH 1.3: word families, collocations, phrase patterns, productive transfer, fourth 100-page volume. Expand corpus import with verified sources and author examples incrementally. Continue RUSSIAN 5.1, UZBEK 6.1, DAVLAT PRO 4.0 and unified Learning Core per MASTER roadmap.
