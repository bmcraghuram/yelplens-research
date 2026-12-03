# Project summary

Complete source records: 6990280; eligible AZ restaurant reviews before quality: 267036; quality retained: 266383. Source dates: 2005-02-16 03:23:22 through 2022-01-19 19:48:45. Historical count agreement is not proof of original dataset byte identity.

Main retained 29992 reviews from 520 restaurants and 11 cities; requested30000. Date window2015-01-01 00:06:58 through2021-12-31 23:43:05. Selected-business eligible source pool44856; conditional review inclusion0.6688068485821295; business inclusion0.22463496817671283.

| Prespecified question/hypothesis | Observed status |
|---|---|
| H2 | not supported under the prespecified .02/positive-interval rule |
| H1 | not established by the temporal interval; composition/time sensitivity still matters |
| H3 | exploratory topic evidence; semantic correctness and human validation unresolved |
| H4 | overall selective error reduction observed; strong class-conditional failure prevents a uniform reliability claim |
| H5 | not supported: fixed drift policy never triggered; at its realized zero-label budget it equals frozen prediction. Periodic updates consume additional labels and are not a matched-realized-cost superiority comparison. |
| H6 | not supported under the prespecified .01-MAE/negative-interval rule |


Observational Yelp platform data do not identify pandemic causality or all-customer behavior. Raw city labels include an apparent spelling variant, and the geography is concentrated in the Tucson region. Business/review two-stage sampling, sparse-business and future-support selection, reviewer overlap, shared regional shocks and imperfect language/near-duplicate screening limit inference. Restaurant bootstrap intervals are conditional on the cohort/model; temporal-block sensitivity has few blocks. Unvalidated topic words are not expert semantic labels. Some bounded MLP/NMF fits reached iteration caps; convergence is not assumed. Modern encoder pretraining prevents claiming strict historical deployment availability. Human annotations and inter-annotator agreement are absent. Fine-tuning/additional encoders and alternative-boundary refits were not executed. Public findings sharing still requires applicable Yelp review. Local Git metadata writes are denied; remote API publication and content verification are documented separately from a local HEAD match.
