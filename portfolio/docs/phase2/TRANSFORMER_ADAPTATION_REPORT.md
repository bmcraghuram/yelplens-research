# Transformer Adaptation Report

Owner-only local empirical report. Unpublished, AI-assisted, not peer reviewed. Sharing permission has not been established.

Selected before confirmation: partial_1000_123. Matched frozen head: linear_1000_123. Difference 0.052703, restaurant-cluster 95% interval [0.03122772332969511, 0.07215565972480675], 1,000 replicates over 964 restaurants. Prespecified primary success: True.

| model | n | macro_f1 | balanced_accuracy | per_class_f1 | nll | brier | ece | inference_seconds |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| linear_1000_123 | 3999 | 0.604975 | 0.603721 | [0.7873134328358209, 0.12244897959183673, 0.9051629439765654] | 0.446416 | 0.241503 | 0.013483 | 0.084813 |
| svm_1000_123 | 3999 | 0.564113 | 0.584780 | [0.7828467153284672, 0.006172839506172839, 0.9033199562203575] | 0.456100 | 0.246085 | 0.018672 | 0.035938 |
| mlp_1000_123 | 3999 | 0.634978 | 0.633996 | [0.7651764705882353, 0.24496124031007752, 0.8947972456006121] | 0.501909 | 0.275276 | 0.009649 | 0.043309 |
| frozen_torch_1000_123 | 3999 | 0.606422 | 0.604262 | [0.7876520112254444, 0.12658227848101267, 0.905032021957914] | 0.446679 | 0.241720 | 0.013498 | 37.387265 |
| partial_1000_123 | 3999 | 0.657678 | 0.654697 | [0.783677482792527, 0.28488372093023256, 0.9044730856709629] | 0.463327 | 0.255140 | 0.014122 | 36.112268 |

This supports bounded last-layer adaptation against the matched small-training frozen head on different restaurants in the same 2021 era. It does not establish a newer encoder advantage, future-era robustness, or superiority to the full-training Phase1 fusion model. The seed and model were selected using development data; intervals describe test-restaurant sampling conditional on that selection.

| name | training_n | seed | development_macro_f1 | trainable_parameters | optimization_steps | best_epoch | seconds |
| --- | --- | --- | --- | --- | --- | --- | --- |
| linear_1000_21 | 1000 | 21 | 0.641626 | 1155 | 0 | None | 0.085198 |
| svm_1000_21 | 1000 | 21 | 0.650233 | 1155 | 0 | None | 0.134939 |
| mlp_1000_21 | 1000 | 21 | 0.678916 | 24768 | 0 | None | 0.592913 |
| frozen_torch_1000_21 | 1000 | 21 | 0.641626 | 1155 | 125 | 0 | 10.868973 |
| partial_1000_21 | 1000 | 21 | 0.641626 | 1775619 | 125 | 0 | 18.420117 |
| lora_1000_21 | 1000 | 21 | 0.652433 | 7299 | 375 | 3 | 39.561070 |
| linear_1000_42 | 1000 | 42 | 0.641626 | 1155 | 0 | None | 0.069338 |
| svm_1000_42 | 1000 | 42 | 0.650233 | 1155 | 0 | None | 0.134297 |
| mlp_1000_42 | 1000 | 42 | 0.687641 | 24768 | 0 | None | 0.580358 |
| frozen_torch_1000_42 | 1000 | 42 | 0.641626 | 1155 | 125 | 0 | 8.437426 |
| partial_1000_42 | 1000 | 42 | 0.683948 | 1775619 | 375 | 3 | 66.610091 |
| lora_1000_42 | 1000 | 42 | 0.655716 | 7299 | 375 | 3 | 41.120553 |
| linear_1000_123 | 1000 | 123 | 0.641626 | 1155 | 0 | None | 0.069448 |
| svm_1000_123 | 1000 | 123 | 0.650233 | 1155 | 0 | None | 0.147465 |
| mlp_1000_123 | 1000 | 123 | 0.664228 | 24768 | 0 | None | 0.582310 |
| frozen_torch_1000_123 | 1000 | 123 | 0.643533 | 1155 | 250 | 1 | 17.186250 |
| partial_1000_123 | 1000 | 123 | 0.703854 | 1775619 | 375 | 3 | 54.947621 |
| lora_1000_123 | 1000 | 123 | 0.652538 | 7299 | 250 | 1 | 28.050477 |
| linear_3000_21 | 3000 | 21 | 0.625170 | 1155 | 0 | None | 0.106347 |
| svm_3000_21 | 3000 | 21 | 0.627479 | 1155 | 0 | None | 0.498923 |
| mlp_3000_21 | 3000 | 21 | 0.664191 | 24768 | 0 | None | 1.607424 |
| frozen_torch_3000_21 | 3000 | 21 | 0.625170 | 1155 | 375 | 0 | 18.977234 |
| partial_3000_21 | 3000 | 21 | 0.699526 | 1775619 | 1125 | 2 | 146.978432 |
| lora_3000_21 | 3000 | 21 | 0.625170 | 7299 | 375 | 0 | 33.379867 |
| linear_3000_42 | 3000 | 42 | 0.625170 | 1155 | 0 | None | 0.143516 |
| svm_3000_42 | 3000 | 42 | 0.627479 | 1155 | 0 | None | 0.633022 |
| mlp_3000_42 | 3000 | 42 | 0.660600 | 24768 | 0 | None | 1.624632 |
| frozen_torch_3000_42 | 3000 | 42 | 0.625170 | 1155 | 375 | 0 | 18.743489 |
| partial_3000_42 | 3000 | 42 | 0.685497 | 1775619 | 1125 | 2 | 146.816141 |
| lora_3000_42 | 3000 | 42 | 0.625170 | 7299 | 375 | 0 | 32.148892 |
| linear_3000_123 | 3000 | 123 | 0.625170 | 1155 | 0 | None | 0.125328 |
| svm_3000_123 | 3000 | 123 | 0.627479 | 1155 | 0 | None | 0.472528 |
| mlp_3000_123 | 3000 | 123 | 0.651062 | 24768 | 0 | None | 1.619199 |
| frozen_torch_3000_123 | 3000 | 123 | 0.625170 | 1155 | 375 | 0 | 19.125729 |
| partial_3000_123 | 3000 | 123 | 0.656991 | 1775619 | 1125 | 2 | 147.660204 |
| lora_3000_123 | 3000 | 123 | 0.625170 | 7299 | 375 | 0 | 32.016480 |

Training cost excludes shared cached first-five-layer inference. Inference cost includes method-specific final-layer/calibration work and, for neural methods, cached-development-state loading. These are not total end-to-end latency estimates. Cached float16 prefix states are used identically in controlled comparisons. Three epochs do not establish convergence. MLP parameter entries in the original frozen trial log count weight matrices only; biases are excluded, unlike neural adaptation counts.

The development-only amendment warm-started all neural heads from identical fitted Logistic coefficients and allowed epoch zero. Interrupted random-head pilot artifacts are retained. The primary confirmation protocol and selected model were frozen before outcomes. LoRA uses rank-four query/value updates in the sixth block; it does not adapt all layers. The selected partial head has 1,775,619 trainable parameters; the LoRA configuration has 7,299.
