# PLAN — NLP Suite

What comes next, in order, one line each. The evidence and the how for every item are in [docs/future-work.md](docs/future-work.md), under the section named in brackets. How to fix an issue is in [CLAUDE.md](CLAUDE.md#fixing-an-issue); how a release goes and is checked is in future-work's [Release checks](docs/future-work.md#release-checks). What has shipped is in [CHANGELOG.md](CHANGELOG.md).

**Last updated:** 7 Dec 2026, after v1.6.56 (released 7 Dec). Releases and the decisions below are Cora's (handed over by Roberto).

## Next, in order

Order decided by Cora on 3 Dec: the analyses students use most come before the UI overhaul. On 7 Dec she moved MALLET 2.1 up to second: it is small, confirmed on the Mac, and topic modeling is in the course. Each release goes through the full release checks.

1. **Windows by hand, on 1.6.56, before classes** (Cora or a volunteer). Nobody has used the app on Windows since 1.6.42; the checklist is below. In the same session, check MALLET 2.1 on a Java runtime with `jdk.jshell`: `mallet.bat`, and one CoreNLP tool on that runtime [MALLET 2.1].
2. **MALLET 2.1**, its own release with its own release check [MALLET 2.1]. Confirmed on the Mac (5 Dec); left: the jlink build on the Windows runner, and a tool-sweep recipe that downloads MALLET so the release check runs topic modeling.
3. **Analysis left from 1.6.56** [Outdated NLP tools and models]:
   - the in-context embeddings read the embedding-model setting (group word pieces with `word_ids()`); WSI can follow
   - re-time a fresh unzip's first BERTopic run on Windows [Performance]
   - GLiNER in the course (a TIPS session)
4. **Characters and the classifier:** check the character tools against a hand-coded chapter before they change again; characters from coreference, not only names; the classifier with the configurable embeddings.
5. **UI overhaul**, as its own releases [UI overhaul]. First `ui/chrome-fixes` (the ⓘ, version label, "Paste text…", RUN and CLOSE in the corner): check it on Windows (finding #20), then the rest of "Content and chrome first". Then the first-run experience (#580) and running-time estimates in the reminders (#883, #547).
6. **SRL** (#129) and a non-CoreNLP path for OpenIE, enhanced dependencies, clauses and dates [Outdated NLP tools and models].
7. **A documentation site in place of the wiki** [Documentation site]. Tell Roberto before switching.
8. **The updater's other limit:** no resume of a broken download [The updater].

## Deadlines

- **Before classes:** the Windows check (Next, 1).
- **Before June 2027:** Google Earth Pro out, folium maps everywhere [Google Earth Pro].
- **Before Python 3.13's end (October 2029):** replace Gensim LDA with scikit-learn's; build gensim from source for Word2Vec, or drop it [Python 3.14 and gensim]. Python stays on 3.13 until then.

## Waiting on Roberto

- His notes, triaged 3 Dec: send him the "his call" list (wishlist or close) and the 1.6.56 analysis features to confirm [Open issues, Roberto's notes].
- #1566's "Normalize" label.
- Maverick coreference under a non-commercial licence [Outdated NLP tools and models, NER and coreference].
- Folding the six hub windows into the menu, before the CTk conversion [UI overhaul, finding #11 and Proposed order].

## Only if needed

- #1507: most of the time is Stanza's own tokenizer, so only a faster tokenizer would help.
- GlotLID language detection, if a corpus needs low-resource languages.

## Windows check by hand (Next, 1)

CI covers the rest (sweep, bundle gate, layout at 1920x1080, gallery, self-updater). By hand, on the 1.6.56 zip:

1. The menu from the zip, and the first run of each tool that downloads models: BERT NER, BERTopic, fastcoref and Stanza coreference, WSI with BERT, a first Stanza download (#1704), a CoreNLP parse with the bundled JRE.
2. Shape of Stories with Hierarchical Clustering; NRC and SentiWordNet; #1705's start-up popups (the menu with an empty `config/`, each Setup GUI); the logo.
3. The self-updater from an older install (1.6.46 or 1.6.47) through the Windows (PowerShell) swap script. Read `%TEMP%\NLP_Suite_update.log`.
4. MALLET 2.1 (for Next, 2): build a Java runtime with `jdk.jshell` by the jlink command in future-work's MALLET 2.1, put it in place of the zip's `jre`, then run Topic modeling via MALLET with 2.1.1 (`mallet.bat`) and one CoreNLP parse. Compare the CoreNLP output with the bundled JRE's.

Ask students who report update problems to send the update log to coralynn.yang@emory.edu.
