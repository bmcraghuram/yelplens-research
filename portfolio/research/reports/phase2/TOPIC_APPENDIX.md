Owner-only local empirical report. Unpublished, AI-assisted, not peer reviewed. Sharing permission has not been established.

Full BERTopic is blocked by the absent compatible external HDBSCAN wheel; the attempted offline installation log is retained. Existing LDA, NMF and contextual K-means+c-TF-IDF are preserved. The extra PCA+sklearn HDBSCAN density baseline is not BERTopic.

{
  "name": "PCA plus sklearn HDBSCAN; NOT full BERTopic",
  "development_training_reviews": 3000,
  "clusters": 2,
  "outlier_proportion": 0.717,
  "assignment_coverage": 0.283
}

| old_period | new_period | old | new | combined_similarity | word_cosine | semantic_cosine | margin_to_next | accepted |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2018 | 2019 | 0 | 5 | 0.952488 | 0.906841 | 0.998136 | 0.345494 | True |
| 2018 | 2019 | 1 | 1 | 0.984134 | 0.970425 | 0.997842 | 0.374750 | True |
| 2018 | 2019 | 2 | 4 | 0.964792 | 0.942816 | 0.986768 | 0.469720 | True |
| 2018 | 2019 | 3 | 0 | 0.842972 | 0.695028 | 0.990916 | 0.000000 | False |
| 2018 | 2019 | 4 | 6 | 0.982778 | 0.967159 | 0.998397 | 0.366967 | True |
| 2018 | 2019 | 5 | 7 | 0.972426 | 0.947648 | 0.997205 | 0.403427 | True |
| 2018 | 2019 | 6 | 3 | 0.981183 | 0.966194 | 0.996171 | 0.463059 | True |
| 2018 | 2019 | 7 | 2 | 0.571235 | 0.205153 | 0.937318 | 0.000000 | False |
| 2019 | 2020 | 0 | 0 | 0.937362 | 0.880588 | 0.994136 | 0.327926 | True |
| 2019 | 2020 | 1 | 1 | 0.959695 | 0.927798 | 0.991592 | 0.369750 | True |
| 2019 | 2020 | 2 | 2 | 0.897735 | 0.809416 | 0.986054 | 0.255827 | True |
| 2019 | 2020 | 3 | 3 | 0.974119 | 0.955507 | 0.992730 | 0.477454 | True |
| 2019 | 2020 | 4 | 5 | 0.559592 | 0.255445 | 0.863740 | 0.000000 | False |
| 2019 | 2020 | 5 | 6 | 0.699647 | 0.434425 | 0.964868 | -0.048391 | False |
| 2019 | 2020 | 6 | 7 | 0.931369 | 0.866464 | 0.996274 | 0.373981 | True |
| 2019 | 2020 | 7 | 4 | 0.444303 | 0.054977 | 0.833628 | -0.068919 | False |
| 2020 | 2021 | 0 | 6 | 0.649076 | 0.344118 | 0.954034 | 0.000000 | False |
| 2020 | 2021 | 1 | 1 | 0.974564 | 0.952390 | 0.996739 | 0.364283 | True |
| 2020 | 2021 | 2 | 2 | 0.846856 | 0.705575 | 0.988137 | 0.263572 | False |
| 2020 | 2021 | 3 | 3 | 0.972073 | 0.949502 | 0.994643 | 0.481576 | True |
| 2020 | 2021 | 4 | 5 | 0.959236 | 0.921999 | 0.996473 | 0.421196 | True |
| 2020 | 2021 | 5 | 4 | 0.873914 | 0.754789 | 0.993039 | 0.309026 | False |
| 2020 | 2021 | 6 | 7 | 0.638678 | 0.324809 | 0.952547 | 0.023848 | False |
| 2020 | 2021 | 7 | 0 | 0.922292 | 0.847863 | 0.996721 | 0.183665 | True |

Rejection threshold 0.8957125625918647 was calibrated on split-half2018 topic alignment. Vocabulary shared across historical periods is explicitly retrospective. Period NMF uses seeds21/42/123 and five review-bootstrap refits per year; these refits do not establish restaurant-cluster topic-model uncertainty. Common-reference prevalence uses1,000 restaurant resamples; persistent-restaurant and rating-composition sensitivities are supplied separately. Hungarian split/merge edges are candidate interpretations, not verified semantic events.

Alignment margins/seed and5 bootstrap fits quantify instability, not human semantic truth. Split/merge edges are candidate similarities, not verified semantic events. Combined period vocabulary is retrospective and never used for predictive confirmation. Period-specific bootstrap resamples reviews; primary prevalence intervals cluster restaurants. Full BERTopic separately blocked by missing native hdbscan wheel.

Year 2018; reviews 5315
| topic | words | prevalence | negative_fraction |
| --- | --- | --- | --- |
| 0 | place, love, best, amazing, tucson, staff, food, friendly, ve, delicious | 816 | 0.068627 |
| 1 | order, time, minutes, food, came, table, took, got, server, service | 1158 | 0.589810 |
| 2 | ramen, spicy, broth, tonkotsu, noodles, bowl, raijin, miso, garlic, worth | 255 | 0.094118 |
| 3 | good, chicken, really, sauce, like, pretty, rice, pork, flavor, nice | 1323 | 0.176115 |
| 4 | great, service, food, atmosphere, friendly, nice, excellent, fun, good, dinner | 708 | 0.064972 |
| 5 | burger, fries, burgers, cheese, onion, like, rings, bacon, just, good | 358 | 0.229050 |
| 6 | pizza, crust, salad, cheese, slice, delivery, pizzas, wings, salads, bread | 231 | 0.225108 |
| 7 | breakfast, eggs, coffee, pancake, benedict, delicious, pancakes, snickerdoodle, bacon, toast | 466 | 0.066524 |


Year 2019; reviews 4794
| topic | words | prevalence | negative_fraction |
| --- | --- | --- | --- |
| 0 | good, really, food, nice, place, pretty, service, little, price, clean | 427 | 0.112412 |
| 1 | time, order, minutes, food, wait, table, came, just, said, asked | 1134 | 0.604938 |
| 2 | chicken, ordered, sauce, rice, sandwich, delicious, cheese, meat, salad, pork | 823 | 0.240583 |
| 3 | pizza, crust, cheese, best, pepperoni, salad, brooklyn, slice, pizzas, sauce | 243 | 0.205761 |
| 4 | ramen, noodles, broth, spicy, noodle, bowl, garlic, tonkotsu, pork, udon | 214 | 0.149533 |
| 5 | place, amazing, best, friendly, staff, love, breakfast, delicious, tucson, ve | 1140 | 0.050000 |
| 6 | great, food, service, atmosphere, excellent, awesome, prices, recommend, customer, drinks | 548 | 0.047445 |
| 7 | burger, fries, burgers, like, cooked, cheese, patty, veggie, zinburger, robin | 265 | 0.230189 |


Year 2020; reviews 3344
| topic | words | prevalence | negative_fraction |
| --- | --- | --- | --- |
| 0 | good, really, fries, burger, food, nice, pretty, like, got, just | 355 | 0.152113 |
| 1 | order, time, minutes, food, got, ordered, just, said, wait, came | 910 | 0.615385 |
| 2 | chicken, noodles, soup, delicious, rice, spicy, beef, pork, sauce, ordered | 524 | 0.141221 |
| 3 | pizza, crust, fiamme, slice, brooklyn, cheese, pepperoni, dough, pizzas, toppings | 149 | 0.228188 |
| 4 | tacos, taco, asada, carne, salsa, fish, mexican, chips, al, meat | 224 | 0.258929 |
| 5 | best, tucson, ve, love, place, ramen, favorite, town, amazing, bbq | 400 | 0.065000 |
| 6 | breakfast, burrito, burritos, coffee, delicious, wait, chorizo, line, barrio, morning | 254 | 0.086614 |
| 7 | great, food, service, recommend, amazing, place, highly, friendly, staff, delicious | 528 | 0.045455 |


Year 2021; reviews 3817
| topic | words | prevalence | negative_fraction |
| --- | --- | --- | --- |
| 0 | great, service, food, atmosphere, good, excellent, awesome, customer, come, place | 355 | 0.033803 |
| 1 | order, minutes, time, wait, food, asked, just, told, said, table | 942 | 0.664544 |
| 2 | good, chicken, really, got, sauce, rice, like, salad, beef, ordered | 622 | 0.212219 |
| 3 | pizza, crust, pepperoni, pizzas, detroit, cheese, sauce, salad, toppings, slice | 174 | 0.270115 |
| 4 | amazing, love, place, best, tucson, ve, recommend, favorite, highly, breakfast | 602 | 0.054817 |
| 5 | tacos, taco, salsa, chips, asada, carne, burrito, pastor, salsas, street | 284 | 0.200704 |
| 6 | burger, fries, burgers, cheese, sweet, try, menu, potato, ordered, onion | 217 | 0.262673 |
| 7 | staff, friendly, delicious, nice, super, food, definitely, helpful, menu, clean | 621 | 0.074074 |
