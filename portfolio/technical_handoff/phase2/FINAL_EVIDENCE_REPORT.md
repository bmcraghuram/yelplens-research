# Final evidence report — executed study, verified private code release, explicit acceptance gaps

1. **Repository and privacy.** https://github.com/bmcraghuram/yelplens-research, owned by authenticated bmcraghuram; private visibility rechecked after publication. Published through the connected GitHub app. All81 remote file Git-blob hashes match local raw file bytes; no unexpected files exist remotely.

2. **Release SHA.** main:450c7a93c5f50651201f572dddc814d418bdb12e. Parent:783a6aa142a3889765e1ce23b4fc31d12ffc996f. No force push/history rewrite. Local .git/index.lock writes were denied, so matching local HEAD is not claimed. This is a documented acceptance gap, distinct from the verified remote release/content parity.

3. **Source.** Complete stream:6,990,280 review records. AZ Restaurants exact-token eligibility:267,036 reviews,2,671 businesses; normalized exact-text deduplication retained266,383 and excluded653 duplicates. Source date range2005-02-16 03:23:22 through2022-01-19 19:48:45. Owner confirmed a fresh download; snapshot is hash-identified, not assigned an invented version. Matching historical counts do not prove historical byte identity.

4. **Samples.** Real pilot3000 reviews,387 restaurants,8 raw city labels,2015–2020. Main hash sample requested30000;8 cross-split near-duplicate-linked later reviews were excluded, retaining29,992. Selected-business eligible2015–2021 source pool44,856. Sampling selected600 businesses before reviews; review inclusion is conditional on that business draw. No synthetic review entered research.

5. **Coverage.** Main520 restaurants and11 raw city labels, concentrated in the Tucson region. Tuscon is an apparent spelling variant alongside Tucson;11 labels are not11 independently verified municipalities. No statewide/all-customer representativeness is claimed.

6. **Exact main windows and splits.** Window2015-01-01 00:06:58 through2021-12-31 23:43:05. Non-reserved train2015–2018:14,819; development2019:3928; calibration2020:2727; temporal final2021:3003. Reserved unseen-business final2021:814. Earlier reserved rows4701 are retained descriptively and excluded from fit/tuning/calibration. Pilot final is2020, protecting main2021. Temporal non-reserved businesses are not necessarily all previously observed in training.

7. **Executed methods.** Majority; VADER±.05; word TF-IDF+Logistic, Linear SVM, Multinomial NB; character TF-IDF+Logistic; frozen MiniLM-L6+Logistic/SVM/64-unit MLP; lexical-contextual fusion. LDA, NMF and MiniBatchKMeans+c-TF-IDF used common train-reference spaces and three seeds. Additional methods include64-feature bounded RBF-MMD, JS/cosine drift, calibration, four confidence rankings, learning curves, seed/subgroup controls, rolling updates and regularized future-outcome models. No full BERTopic/UMAP/HDBSCAN, extra encoder or transformer fine-tuning is falsely claimed.

8. **Runtime/resources.** Source streaming107.62s. Pilot279.74s including237.69s embedding. Main initial pipeline1688.07s (28.13min), including1051.84s embedding (17.53min); additional finalization is logged separately. Sampled main maximum RSS1,225,367,552 bytes (~1.23GB decimal), under3GiB target; two CPU threads. Model selection/calibration seconds: word Logistic4.17, word SVM1.23, NB.11, character Logistic12.56, contextual Logistic1.36, contextual SVM7.19, MLP53.14, fusion12.43. Feature extraction43.60s; VADER inference30.98s. Cached-feature full-cohort inference is separately recorded, not misrepresented as end-to-end encoder time.

9. **Actual main macro-F1.**

|Method|Temporal n3003|Unseen n814|
|---|---:|---:|
|Majority|.2616|.2656|
|VADER|.5262|.5360|
|Word Logistic|.7080|.7302|
|Word SVM|.6773|.6900|
|Word NB|.6099|.6033|
|Character Logistic|.6757|.7111|
|Contextual Logistic|.6704|.6472|
|Contextual SVM|.6308|.6337|
|Contextual MLP|.6651|.6609|
|Fusion Logistic|.7266|.7349|

10. **Intervals/effects.** Temporal word Logistic95% restaurant CI[.6854,.7301]; contextual[.6496,.6920]; fusion[.7032,.7480]. Contextual-minus-word Δ−.03757, CI[−.06115,−.01137], Holm p.02398. Fusion-minus-word Δ+.01856, CI[.00298,.03498], Holm p.04396; modest and below the primary.02 practical benchmark. Unseen fusion-minus-word Δ+.00466, CI[−.03350,.03782], inconclusive.1000 paired restaurant replicates; repeated model seeds are not independent test observations.

11. **Validated findings.** Strong lexical performance; modest temporal fusion benefit; contextual-only underperformance on this cohort; lower overall selective risk; representation changes under some matched-season tests with explicit sign-exchangeability assumptions. None establishes pandemic causality, conditional concept drift or universal model rankings.

12. **Unsupported/inconclusive hypotheses.** Lexical temporal change−.00717 with CI[−.03925,.02626] does not establish degradation. Standalone contextual superiority fails. Semantic topic correctness lacks human validation. At calibration-selected80% target coverage, word Logistic achieved81.05% coverage and4.85% error versus11.66% full error, but accepted three-star cases had92.93% error at38.08% class coverage: a major conditional failure. Drift policy never triggered; it equals frozen at zero realized labels. Periodic C=1 head updates used1000 new labels and reached.65027 versus frozen.64445; Holm p.23976 does not establish a corrected superiority claim. This separate fixed-C updating experiment is not the selected-C=2 sentiment comparison.

13. **Business backtest.**166 supported business-quarters,66 restaurants; next-quarter sampled negative-rating proportion. Historical mean MAE.11169; regularized history.11788; NLP.11502; NLP+uncertainty.11431. NLP+uncertainty minus history MAE−.00356,95% restaurant CI[−.00847,.00145]; prespecified.01 incremental benefit not established, and simple historical mean has lower observed MAE. Alert precision at10/quarter:.575 versus historical.55 (40 retrospective alerts); no operational/revenue benefit is claimed. Future-support selection and sparse coverage limit generalization.

14. **Limitations.** No expert sentiment annotations; rating-text disagreement; platform/geography selection; imperfect language/duplicate screens; reviewer/time dependence; pretrained overlap/truncation; unvalidated topics; MLP/NMF iteration-cap warnings; limited business support; no causal/deployed benefit. Public findings review remains outstanding.

15. **QA.**32 tests passed,0 failed/errors/skipped in the final clean non-editable installation;9 retained warnings. Desktop/mobile24 route checks, controls/invalid inputs and30 displayed metric-row comparisons passed with no JavaScript errors. Initial temporary-directory, numerical clipping, notebook-history and layout failures were corrected and logged. Extra encoders/fine-tuning/alternative-boundary refits and actual human annotations were not executed, not silently fabricated.

16. **Reproducibility.** Isolated Windows/Python3.14 environment and exact lock; offline wheels; outside-checkout wheel reconstruction and full tests passed. Actual saved prediction metrics, primary bootstrap intervals and business outcome horizons/errors independently matched; source/original/model/artifact hashes recorded. No Docker/cross-platform test claimed. An actual executed research notebook and8-page unpublished PDF manuscript are local. Source/embedding stages resume; inexpensive model/topic stages refit on full restart.

17. **Dashboard.** Running locally at http://127.0.0.1:8501. Restart from project root with `.\.venv\Scripts\python.exe -m yelplens.cli dashboard`. Uses Flask+Plotly, chosen because Streamlit was unavailable offline. No paid API or GPU is needed. Business displays are pseudonymous; raw text stays local.

18. **Manual tasks.** Owner study/reproduction and exact historical contribution verification; optional genuine independent annotation; applicable Yelp review before external findings/manuscript sharing. Local Git checkout synchronization requires an owner-controlled shell/new clone because sandbox metadata writes are denied. Code release is already private and verified; no further upload of restricted artifacts is needed.

19. **Personal verification.** Follow docs/PROJECT_EXPLANATION_GUIDE.md: derive metrics, inspect splits/errors, reproduce key intervals/outcomes, understand class failures and negative results, review references/permissions, and record actual dated contributions. AI-generated implementation and execution are not automatically personal unaided work.

20. **Resume wording.** Currently conservative: “Contributed to an ASU MS Business Analytics team project examining Yelp restaurant-review sentiment and topic evolution.” After personally reproducing/verifying the extension and confirming dissemination permission, describe it as an AI-assisted temporal reliability study with exact verified contributions/results. Do not claim novelty, publication, deployment or unaided authorship.

The empirical core is executed and the private code release is verified. Final acceptance remains partial for local Git HEAD parity and the explicitly documented scope/owner/dissemination limitations. These are not hidden by the existence of source files.
