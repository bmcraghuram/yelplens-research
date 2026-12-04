# Audit of previously inspected empirical evidence

Owner-only local research evidence. Sharing requires applicable permission.

```json
{
  "status": "verified",
  "previous_confirmation": "previously inspected historical evidence; not a new Phase3 holdout",
  "confirmation_metrics": [
    {
      "model": "linear_1000_123",
      "reviews": 3999,
      "macro_f1": 0.6049751188014076,
      "three_star_f1": 0.12244897959183673,
      "metrics_independently_recomputed": true
    },
    {
      "model": "partial_1000_123",
      "reviews": 3999,
      "macro_f1": 0.6576780964645742,
      "three_star_f1": 0.28488372093023256,
      "metrics_independently_recomputed": true
    }
  ],
  "paired": {
    "clusters": 964,
    "replicates": 1000,
    "seed": 42,
    "macro_f1_a": 0.6576780964645742,
    "macro_f1_b": 0.6049751188014078,
    "a_ci95": [
      0.6392969471735357,
      0.6751768559623481
    ],
    "b_ci95": [
      0.5881423719459616,
      0.6221914071865683
    ],
    "paired_difference": 0.05270297766316645,
    "difference_ci95": [
      0.03122772332969511,
      0.07215565972480675
    ],
    "centered_bootstrap_p": 0.000999000999000999
  },
  "main_cohort": {
    "reviews": 29992,
    "restaurants": 520
  },
  "prior_business_results": [
    {
      "model": "historical_average",
      "minimum_origin_reviews": 5,
      "eligible_rows": 254,
      "evaluated_rows": 248,
      "future_outcome_coverage": 0.9763779527559056,
      "restaurants": 110,
      "mae": 0.15123869927437392,
      "rmse": 0.21107710326797555,
      "ranking_spearman": 0.5468243108404384,
      "alert_precision": 0.7368421052631579,
      "false_discovery_fraction": 0.2631578947368421,
      "false_positive_rate": 0.05235602094240838,
      "alerts": 40,
      "resolved_alerts": 38,
      "unresolved_alerts": 2,
      "precision_lower_bound": 0.7,
      "precision_upper_bound": 0.75,
      "lead_time": "next calendar quarter",
      "alert_threshold": 0.4,
      "alert_population": "top ten among historically eligible restaurants before observing future availability; precision/FPR conditional on resolved outcomes; bounds cover all issued alerts"
    },
    {
      "model": "rolling_average",
      "minimum_origin_reviews": 5,
      "eligible_rows": 254,
      "evaluated_rows": 248,
      "future_outcome_coverage": 0.9763779527559056,
      "restaurants": 110,
      "mae": 0.1543881053257295,
      "rmse": 0.2186190950603088,
      "ranking_spearman": 0.5375434992240012,
      "alert_precision": 0.7027027027027027,
      "false_discovery_fraction": 0.2972972972972973,
      "false_positive_rate": 0.05759162303664921,
      "alerts": 40,
      "resolved_alerts": 37,
      "unresolved_alerts": 3,
      "precision_lower_bound": 0.65,
      "precision_upper_bound": 0.725,
      "lead_time": "next calendar quarter",
      "alert_threshold": 0.4,
      "alert_population": "top ten among historically eligible restaurants before observing future availability; precision/FPR conditional on resolved outcomes; bounds cover all issued alerts"
    },
    {
      "model": "seasonal_naive",
      "minimum_origin_reviews": 5,
      "eligible_rows": 254,
      "evaluated_rows": 248,
      "future_outcome_coverage": 0.9763779527559056,
      "restaurants": 110,
      "mae": 0.182118405733787,
      "rmse": 0.2706438621004754,
      "ranking_spearman": 0.40629895704923813,
      "alert_precision": 0.6410256410256411,
      "false_discovery_fraction": 0.358974358974359,
      "false_positive_rate": 0.07329842931937172,
      "alerts": 40,
      "resolved_alerts": 39,
      "unresolved_alerts": 1,
      "precision_lower_bound": 0.625,
      "precision_upper_bound": 0.65,
      "lead_time": "next calendar quarter",
      "alert_threshold": 0.4,
      "alert_population": "top ten among historically eligible restaurants before observing future availability; precision/FPR conditional on resolved outcomes; bounds cover all issued alerts"
    },
    {
      "model": "history",
      "minimum_origin_reviews": 5,
      "eligible_rows": 254,
      "evaluated_rows": 248,
      "future_outcome_coverage": 0.9763779527559056,
      "restaurants": 110,
      "mae": 0.15027654496479373,
      "rmse": 0.20904731443218003,
      "ranking_spearman": 0.5579133206697833,
      "alert_precision": 0.7105263157894737,
      "false_discovery_fraction": 0.2894736842105263,
      "false_positive_rate": 0.05759162303664921,
      "alerts": 40,
      "resolved_alerts": 38,
      "unresolved_alerts": 2,
      "precision_lower_bound": 0.675,
      "precision_upper_bound": 0.725,
      "lead_time": "next calendar quarter",
      "alert_threshold": 0.4,
      "alert_population": "top ten among historically eligible restaurants before observing future availability; precision/FPR conditional on resolved outcomes; bounds cover all issued alerts"
    },
    {
      "model": "topics",
      "minimum_origin_reviews": 5,
      "eligible_rows": 254,
      "evaluated_rows": 248,
      "future_outcome_coverage": 0.9763779527559056,
      "restaurants": 110,
      "mae": 0.1521422172581694,
      "rmse": 0.21271270768157188,
      "ranking_spearman": 0.535036386550847,
      "alert_precision": 0.7297297297297297,
      "false_discovery_fraction": 0.2702702702702703,
      "false_positive_rate": 0.05235602094240838,
      "alerts": 40,
      "resolved_alerts": 37,
      "unresolved_alerts": 3,
      "precision_lower_bound": 0.675,
      "precision_upper_bound": 0.75,
      "lead_time": "next calendar quarter",
      "alert_threshold": 0.4,
      "alert_population": "top ten among historically eligible restaurants before observing future availability; precision/FPR conditional on resolved outcomes; bounds cover all issued alerts"
    },
    {
      "model": "contextual_sentiment",
      "minimum_origin_reviews": 5,
      "eligible_rows": 254,
      "evaluated_rows": 248,
      "future_outcome_coverage": 0.9763779527559056,
      "restaurants": 110,
      "mae": 0.15113272928297497,
      "rmse": 0.21084865739329048,
      "ranking_spearman": 0.5570862761147933,
      "alert_precision": 0.7105263157894737,
      "false_discovery_fraction": 0.2894736842105263,
      "false_positive_rate": 0.05759162303664921,
      "alerts": 40,
      "resolved_alerts": 38,
      "unresolved_alerts": 2,
      "precision_lower_bound": 0.675,
      "precision_upper_bound": 0.725,
      "lead_time": "next calendar quarter",
      "alert_threshold": 0.4,
      "alert_population": "top ten among historically eligible restaurants before observing future availability; precision/FPR conditional on resolved outcomes; bounds cover all issued alerts"
    },
    {
      "model": "nlp_uncertainty",
      "minimum_origin_reviews": 5,
      "eligible_rows": 254,
      "evaluated_rows": 248,
      "future_outcome_coverage": 0.9763779527559056,
      "restaurants": 110,
      "mae": 0.15425659152931964,
      "rmse": 0.21522899889078528,
      "ranking_spearman": 0.5273197340267795,
      "alert_precision": 0.7297297297297297,
      "false_discovery_fraction": 0.2702702702702703,
      "false_positive_rate": 0.05235602094240838,
      "alerts": 40,
      "resolved_alerts": 37,
      "unresolved_alerts": 3,
      "precision_lower_bound": 0.675,
      "precision_upper_bound": 0.75,
      "lead_time": "next calendar quarter",
      "alert_threshold": 0.4,
      "alert_population": "top ten among historically eligible restaurants before observing future availability; precision/FPR conditional on resolved outcomes; bounds cover all issued alerts"
    },
    {
      "model": "nlp_drift",
      "minimum_origin_reviews": 5,
      "eligible_rows": 254,
      "evaluated_rows": 248,
      "future_outcome_coverage": 0.9763779527559056,
      "restaurants": 110,
      "mae": 0.15494031001160663,
      "rmse": 0.21603512061372893,
      "ranking_spearman": 0.5252226788726974,
      "alert_precision": 0.7297297297297297,
      "false_discovery_fraction": 0.2702702702702703,
      "false_positive_rate": 0.05235602094240838,
      "alerts": 40,
      "resolved_alerts": 37,
      "unresolved_alerts": 3,
      "precision_lower_bound": 0.675,
      "precision_upper_bound": 0.75,
      "lead_time": "next calendar quarter",
      "alert_threshold": 0.4,
      "alert_population": "top ten among historically eligible restaurants before observing future availability; precision/FPR conditional on resolved outcomes; bounds cover all issued alerts"
    }
  ],
  "prior_matched_adaptation": {
    "status": "executed exploratory sensitivity",
    "labels_each": 471,
    "updates_each": 1,
    "periodic_metrics": {
      "n": 3003,
      "macro_f1": 0.6466809265997279,
      "accuracy": 0.8664668664668664,
      "balanced_accuracy": 0.6495889096325542,
      "macro_precision": 0.7158169757532763,
      "macro_recall": 0.6495889096325542,
      "per_class_f1": [
        0.8362779740871613,
        0.16822429906542055,
        0.9355405066466015
      ],
      "confusion_matrix": [
        [
          710,
          19,
          75
        ],
        [
          125,
          27,
          108
        ],
        [
          59,
          15,
          1865
        ]
      ],
      "nll": 0.36028314312724985,
      "brier": 0.19343062393347918,
      "ece": 0.01871568409403583,
      "reliability_bins": [
        {
          "bin": 3,
          "n": 25,
          "accuracy": 0.2,
          "confidence": 0.3753764383239455
        },
        {
          "bin": 4,
          "n": 156,
          "accuracy": 0.4166666666666667,
          "confidence": 0.4540915964096702
        },
        {
          "bin": 5,
          "n": 186,
          "accuracy": 0.5913978494623656,
          "confidence": 0.5510269861652263
        },
        {
          "bin": 6,
          "n": 181,
          "accuracy": 0.6298342541436464,
          "confidence": 0.6535493354254006
        },
        {
          "bin": 7,
          "n": 275,
          "accuracy": 0.8,
          "confidence": 0.7571017974940496
        },
        {
          "bin": 8,
          "n": 433,
          "accuracy": 0.8868360277136259,
          "confidence": 0.8580761118619018
        },
        {
          "bin": 9,
          "n": 1747,
          "accuracy": 0.9753863766456783,
          "confidence": 0.9697028965093394
        }
      ],
      "auroc_ovr_macro": 0.9258077824907401
    },
    "composite_metrics": {
      "policy": "composite_budget1",
      "labels": 471,
      "updates": 1,
      "triggers": 1,
      "recalibrations": 1,
      "worst_quarter_f1": 0.6321458500219189,
      "n": 3003,
      "macro_f1": 0.6438784778850535,
      "accuracy": 0.8654678654678655,
      "balanced_accuracy": 0.6477203547331248,
      "macro_precision": 0.7115972542340003,
      "macro_recall": 0.6477203547331248,
      "per_class_f1": [
        0.8336272780717225,
        0.1625,
        0.9355081555834379
      ],
      "confusion_matrix": [
        [
          709,
          19,
          76
        ],
        [
          128,
          26,
          106
        ],
        [
          60,
          15,
          1864
        ]
      ],
      "nll": 0.3601328022147558,
      "brier": 0.19349488609316068,
      "ece": 0.010199779717109302,
      "reliability_bins": [
        {
          "bin": 3,
          "n": 22,
          "accuracy": 0.18181818181818182,
          "confidence": 0.3767512666031589
        },
        {
          "bin": 4,
          "n": 140,
          "accuracy": 0.40714285714285714,
          "confidence": 0.45617165270042315
        },
        {
          "bin": 5,
          "n": 163,
          "accuracy": 0.5398773006134969,
          "confidence": 0.5497655545138578
        },
        {
          "bin": 6,
          "n": 179,
          "accuracy": 0.6089385474860335,
          "confidence": 0.6496325060456491
        },
        {
          "bin": 7,
          "n": 238,
          "accuracy": 0.7857142857142857,
          "confidence": 0.7550976517380128
        },
        {
          "bin": 8,
          "n": 412,
          "accuracy": 0.8640776699029126,
          "confidence": 0.857339473248867
        },
        {
          "bin": 9,
          "n": 1849,
          "accuracy": 0.9724175229853975,
          "confidence": 0.9726979336784212
        }
      ],
      "auroc_ovr_macro": 0.9251758411245327
    },
    "paired_composite_minus_periodic": {
      "clusters": 284,
      "replicates": 1000,
      "seed": 42,
      "macro_f1_a": 0.6438784778850535,
      "macro_f1_b": 0.6466809265997279,
      "a_ci95": [
        0.6225459279314525,
        0.6647551123685039
      ],
      "b_ci95": [
        0.625153842396993,
        0.6691787205377316
      ],
      "paired_difference": -0.002802448714674388,
      "difference_ci95": [
        -0.007686005184168751,
        0.0001939104426833231
      ],
      "centered_bootstrap_p": 0.13086913086913088
    },
    "periodic_timeline": [
      {
        "quarter": "2021Q1",
        "labels": 0,
        "updates": 0,
        "latest_acquired_date": null,
        "label_latest_allowed_month": "2020-11",
        "n": 767,
        "macro_f1": 0.6670851171775071,
        "accuracy": 0.8683181225554107,
        "balanced_accuracy": 0.6692411203045666,
        "macro_precision": 0.7448914431673052,
        "macro_recall": 0.6692411203045666,
        "per_class_f1": [
          0.8192771084337349,
          0.23655913978494625,
          0.9454191033138402
        ],
        "confusion_matrix": [
          [
            170,
            4,
            16
          ],
          [
            41,
            11,
            21
          ],
          [
            14,
            5,
            485
          ]
        ],
        "nll": 0.36244935381022636,
        "brier": 0.19520416903127297,
        "ece": 0.012829008875859273,
        "reliability_bins": [
          {
            "bin": 3,
            "n": 7,
            "accuracy": 0.42857142857142855,
            "confidence": 0.3732231203602655
          },
          {
            "bin": 4,
            "n": 37,
            "accuracy": 0.4594594594594595,
            "confidence": 0.4556919691981289
          },
          {
            "bin": 5,
            "n": 39,
            "accuracy": 0.5641025641025641,
            "confidence": 0.5485246783964911
          },
          {
            "bin": 6,
            "n": 50,
            "accuracy": 0.58,
            "confidence": 0.6573463893157792
          },
          {
            "bin": 7,
            "n": 68,
            "accuracy": 0.8088235294117647,
            "confidence": 0.7591936352244755
          },
          {
            "bin": 8,
            "n": 104,
            "accuracy": 0.8557692307692307,
            "confidence": 0.8564858017108409
          },
          {
            "bin": 9,
            "n": 462,
            "accuracy": 0.9761904761904762,
            "confidence": 0.9731844127280351
          }
        ],
        "auroc_ovr_macro": 0.9289897137084843
      },
      {
        "quarter": "2021Q2",
        "labels": 471,
        "updates": 1,
        "latest_acquired_date": "2021-02-28 21:17:19",
        "label_latest_allowed_month": "2021-02",
        "n": 839,
        "macro_f1": 0.6381376245605422,
        "accuracy": 0.8688915375446961,
        "balanced_accuracy": 0.6363824424923153,
        "macro_precision": 0.7132205655709672,
        "macro_recall": 0.6363824424923153,
        "per_class_f1": [
          0.8435114503816794,
          0.14285714285714285,
          0.9280442804428044
        ],
        "confusion_matrix": [
          [
            221,
            4,
            30
          ],
          [
            28,
            5,
            25
          ],
          [
            20,
            3,
            503
          ]
        ],
        "nll": 0.35819492698131045,
        "brier": 0.19341224809866286,
        "ece": 0.01748490914824328,
        "reliability_bins": [
          {
            "bin": 3,
            "n": 5,
            "accuracy": 0.2,
            "confidence": 0.36967728974065384
          },
          {
            "bin": 4,
            "n": 37,
            "accuracy": 0.5135135135135135,
            "confidence": 0.4515641365216134
          },
          {
            "bin": 5,
            "n": 62,
            "accuracy": 0.5483870967741935,
            "confidence": 0.5450415357493997
          },
          {
            "bin": 6,
            "n": 48,
            "accuracy": 0.6875,
            "confidence": 0.6534752187965744
          },
          {
            "bin": 7,
            "n": 63,
            "accuracy": 0.7142857142857143,
            "confidence": 0.752656992514227
          },
          {
            "bin": 8,
            "n": 133,
            "accuracy": 0.8796992481203008,
            "confidence": 0.8612280664720622
          },
          {
            "bin": 9,
            "n": 491,
            "accuracy": 0.9775967413441955,
            "confidence": 0.9677909299204503
          }
        ],
        "auroc_ovr_macro": 0.9246533119500279
      },
      {
        "quarter": "2021Q3",
        "labels": 471,
        "updates": 1,
        "latest_acquired_date": "2021-02-28 21:17:19",
        "label_latest_allowed_month": "2021-05",
        "n": 669,
        "macro_f1": 0.6424644220171377,
        "accuracy": 0.8729446935724963,
        "balanced_accuracy": 0.6479082525847528,
        "macro_precision": 0.7347857456553109,
        "macro_recall": 0.6479082525847528,
        "per_class_f1": [
          0.8408408408408409,
          0.15151515151515152,
          0.9350372736954207
        ],
        "confusion_matrix": [
          [
            140,
            3,
            14
          ],
          [
            21,
            5,
            30
          ],
          [
            15,
            2,
            439
          ]
        ],
        "nll": 0.3493719593483969,
        "brier": 0.1824490235243695,
        "ece": 0.041772311925544744,
        "reliability_bins": [
          {
            "bin": 3,
            "n": 7,
            "accuracy": 0.14285714285714285,
            "confidence": 0.376183708346458
          },
          {
            "bin": 4,
            "n": 33,
            "accuracy": 0.2727272727272727,
            "confidence": 0.45623860514987674
          },
          {
            "bin": 5,
            "n": 36,
            "accuracy": 0.6944444444444444,
            "confidence": 0.5555634624247401
          },
          {
            "bin": 6,
            "n": 39,
            "accuracy": 0.6410256410256411,
            "confidence": 0.6512824097409972
          },
          {
            "bin": 7,
            "n": 72,
            "accuracy": 0.8472222222222222,
            "confidence": 0.7613338324690165
          },
          {
            "bin": 8,
            "n": 96,
            "accuracy": 0.9375,
            "confidence": 0.860877035503604
          },
          {
            "bin": 9,
            "n": 386,
            "accuracy": 0.966321243523316,
            "confidence": 0.9697332092314125
          }
        ],
        "auroc_ovr_macro": 0.9247929840985196
      },
      {
        "quarter": "2021Q4",
        "labels": 471,
        "updates": 1,
        "latest_acquired_date": "2021-02-28 21:17:19",
        "label_latest_allowed_month": "2021-08",
        "n": 728,
        "macro_f1": 0.6349040961465672,
        "accuracy": 0.8557692307692307,
        "balanced_accuracy": 0.6450726039672824,
        "macro_precision": 0.672663133348836,
        "macro_recall": 0.6450726039672824,
        "per_class_f1": [
          0.8403755868544601,
          0.13043478260869565,
          0.9339019189765458
        ],
        "confusion_matrix": [
          [
            179,
            8,
            15
          ],
          [
            35,
            6,
            32
          ],
          [
            10,
            5,
            438
          ]
        ],
        "nll": 0.37043439546331147,
        "brier": 0.2016748532042175,
        "ece": 0.027843410576321212,
        "reliability_bins": [
          {
            "bin": 3,
            "n": 6,
            "accuracy": 0.0,
            "confidence": 0.38169611807471754
          },
          {
            "bin": 4,
            "n": 49,
            "accuracy": 0.40816326530612246,
            "confidence": 0.4533456971088195
          },
          {
            "bin": 5,
            "n": 49,
            "accuracy": 0.5918367346938775,
            "confidence": 0.5572591246023579
          },
          {
            "bin": 6,
            "n": 44,
            "accuracy": 0.6136363636363636,
            "confidence": 0.6513246764562294
          },
          {
            "bin": 7,
            "n": 72,
            "accuracy": 0.8194444444444444,
            "confidence": 0.7547833423532472
          },
          {
            "bin": 8,
            "n": 100,
            "accuracy": 0.88,
            "confidence": 0.8528490480914573
          },
          {
            "bin": 9,
            "n": 408,
            "accuracy": 0.9803921568627451,
            "confidence": 0.9680328337431314
          }
        ],
        "auroc_ovr_macro": 0.9263569038539629
      }
    ],
    "seconds": 0.8232398999971338,
    "interpretation": "Retrospectively matches realized composite label/update costs; schedule remains fixed Q2/Q4 and earliest allowed update is used. Equal costs do not imply identical label dates or label composition. Thresholds are unchanged; no policy is selected on these outcomes. CI is exploratory and unadjusted."
  },
  "preserved_files": 287
}
```

