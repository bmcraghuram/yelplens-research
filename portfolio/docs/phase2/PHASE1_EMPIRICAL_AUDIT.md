# Phase1 Empirical Audit

Owner-only local empirical report. Unpublished, AI-assisted, not peer reviewed. Sharing permission has not been established.

{
  "status": "independently_recomputed",
  "metric_checks": [
    {
      "model": "majority",
      "split": "development",
      "group": "temporal",
      "n": 3928,
      "maximum_discrepancy": 2.220446049250313e-16
    },
    {
      "model": "majority",
      "split": "test",
      "group": "temporal",
      "n": 3003,
      "maximum_discrepancy": 0.0
    },
    {
      "model": "majority",
      "split": "test",
      "group": "unseen",
      "n": 814,
      "maximum_discrepancy": 0.0
    },
    {
      "model": "vader",
      "split": "development",
      "group": "temporal",
      "n": 3928,
      "maximum_discrepancy": 0.0
    },
    {
      "model": "vader",
      "split": "test",
      "group": "temporal",
      "n": 3003,
      "maximum_discrepancy": 0.0
    },
    {
      "model": "vader",
      "split": "test",
      "group": "unseen",
      "n": 814,
      "maximum_discrepancy": 0.0
    },
    {
      "model": "word_logistic",
      "split": "development",
      "group": "temporal",
      "n": 3928,
      "maximum_discrepancy": 2.7755575615628914e-17
    },
    {
      "model": "word_logistic",
      "split": "test",
      "group": "temporal",
      "n": 3003,
      "maximum_discrepancy": 0.0
    },
    {
      "model": "word_logistic",
      "split": "test",
      "group": "unseen",
      "n": 814,
      "maximum_discrepancy": 2.7755575615628914e-17
    },
    {
      "model": "word_svm",
      "split": "development",
      "group": "temporal",
      "n": 3928,
      "maximum_discrepancy": 0.0
    },
    {
      "model": "word_svm",
      "split": "test",
      "group": "temporal",
      "n": 3003,
      "maximum_discrepancy": 2.7755575615628914e-17
    },
    {
      "model": "word_svm",
      "split": "test",
      "group": "unseen",
      "n": 814,
      "maximum_discrepancy": 0.0
    },
    {
      "model": "word_nb",
      "split": "development",
      "group": "temporal",
      "n": 3928,
      "maximum_discrepancy": 2.7755575615628914e-17
    },
    {
      "model": "word_nb",
      "split": "test",
      "group": "temporal",
      "n": 3003,
      "maximum_discrepancy": 1.1102230246251565e-16
    },
    {
      "model": "word_nb",
      "split": "test",
      "group": "unseen",
      "n": 814,
      "maximum_discrepancy": 0.0
    },
    {
      "model": "char_logistic",
      "split": "development",
      "group": "temporal",
      "n": 3928,
      "maximum_discrepancy": 0.0
    },
    {
      "model": "char_logistic",
      "split": "test",
      "group": "temporal",
      "n": 3003,
      "maximum_discrepancy": 5.551115123125783e-17
    },
    {
      "model": "char_logistic",
      "split": "test",
      "group": "unseen",
      "n": 814,
      "maximum_discrepancy": 0.0
    },
    {
      "model": "contextual_logistic",
      "split": "development",
      "group": "temporal",
      "n": 3928,
      "maximum_discrepancy": 0.0
    },
    {
      "model": "contextual_logistic",
      "split": "test",
      "group": "temporal",
      "n": 3003,
      "maximum_discrepancy": 5.551115123125783e-17
    },
    {
      "model": "contextual_logistic",
      "split": "test",
      "group": "unseen",
      "n": 814,
      "maximum_discrepancy": 0.0
    },
    {
      "model": "contextual_svm",
      "split": "development",
      "group": "temporal",
      "n": 3928,
      "maximum_discrepancy": 5.551115123125783e-17
    },
    {
      "model": "contextual_svm",
      "split": "test",
      "group": "temporal",
      "n": 3003,
      "maximum_discrepancy": 2.7755575615628914e-17
    },
    {
      "model": "contextual_svm",
      "split": "test",
      "group": "unseen",
      "n": 814,
      "maximum_discrepancy": 2.7755575615628914e-17
    },
    {
      "model": "contextual_mlp",
      "split": "development",
      "group": "temporal",
      "n": 3928,
      "maximum_discrepancy": 1.1102230246251565e-16
    },
    {
      "model": "contextual_mlp",
      "split": "test",
      "group": "temporal",
      "n": 3003,
      "maximum_discrepancy": 0.0
    },
    {
      "model": "contextual_mlp",
      "split": "test",
      "group": "unseen",
      "n": 814,
      "maximum_discrepancy": 2.7755575615628914e-17
    },
    {
      "model": "fusion_logistic",
      "split": "development",
      "group": "temporal",
      "n": 3928,
      "maximum_discrepancy": 1.1102230246251565e-16
    },
    {
      "model": "fusion_logistic",
      "split": "test",
      "group": "temporal",
      "n": 3003,
      "maximum_discrepancy": 1.1102230246251565e-16
    },
    {
      "model": "fusion_logistic",
      "split": "test",
      "group": "unseen",
      "n": 814,
      "maximum_discrepancy": 0.0
    }
  ],
  "source": {
    "status": "local_only_pending_terms_review",
    "source_url": "https://business.yelp.com/data/resources/open-dataset/",
    "version": "unlabeled local snapshot; identified by file hashes, not presumed historical identity",
    "acquisition_date": null,
    "inspection_date": "2026-12-03",
    "files": [
      {
        "file": "yelp_academic_dataset_business.json",
        "bytes": 118863795,
        "sha256": "392280627d83ecdcbff8006bba5db289f8436ef147d5a103b1ace5b54186727f"
      },
      {
        "file": "yelp_academic_dataset_review.json",
        "bytes": 5341868833,
        "sha256": "a4edc050d14eec25373a75e7ee211d42f49f14f47230837d8c7849eb9c5f2f96"
      },
      {
        "file": "yelp_academic_dataset_checkin.json",
        "bytes": 286958945,
        "sha256": "a20a532ac9a2bb4ced4450ced449fb1c5ee8c1c76a8b2371426c7d8fdd13ffa3"
      }
    ],
    "businesses_total": 150346,
    "az_restaurants": 2671,
    "state_business_counts": {
      "CA": 5203,
      "MO": 10913,
      "AZ": 9912,
      "PA": 34039,
      "TN": 12056,
      "FL": 26330,
      "IN": 11247,
      "LA": 9924,
      "AB": 5573,
      "NV": 7715,
      "ID": 4467,
      "DE": 2265,
      "IL": 2145,
      "NJ": 8536,
      "NC": 1,
      "CO": 3,
      "WA": 2,
      "HI": 2,
      "UT": 1,
      "TX": 4,
      "MT": 1,
      "MI": 1,
      "SD": 1,
      "XMS": 1,
      "MA": 2,
      "VI": 1,
      "VT": 1
    },
    "stream": {
      "offset": 5341868833,
      "counts": {
        "source_lines": 6990280,
        "non_az_restaurant": 6723244,
        "eligible_az_before_quality": 267036,
        "quality_retained": 266383,
        "duplicate_normalized_text": 653
      },
      "monthly": {
        "2014-02": 1588,
        "2011-10": 883,
        "2014-07": 1925,
        "2012-02": 1269,
        "2015-07": 2051,
        "2013-12": 1380,
        "2017-12": 2248,
        "2014-04": 1796,
        "2017-04": 2617,
        "2017-06": 2578,
        "2016-01": 2176,
        "2015-10": 1984,
        "2016-03": 2395,
        "2011-05": 883,
        "2017-09": 2314,
        "2017-05": 2573,
        "2015-05": 2202,
        "2017-07": 2510,
        "2009-10": 200,
        "2016-05": 2445,
        "2012-08": 986,
        "2017-08": 2361,
        "2015-02": 2205,
        "2016-07": 2384,
        "2016-12": 1918,
        "2013-07": 1232,
        "2015-08": 2267,
        "2015-11": 1875,
        "2015-04": 2129,
        "2018-03": 3365,
        "2013-09": 1261,
        "2011-04": 925,
        "2018-02": 3006,
        "2011-01": 802,
        "2014-09": 1788,
        "2014-08": 2027,
        "2011-02": 782,
        "2010-03": 345,
        "2018-07": 2995,
        "2013-01": 1187,
        "2016-02": 2366,
        "2015-01": 2064,
        "2017-03": 2520,
        "2018-06": 2915,
        "2017-10": 2582,
        "2018-09": 2500,
        "2011-09": 1025,
        "2014-03": 1879,
        "2015-03": 2233,
        "2009-05": 187,
        "2013-08": 1492,
        "2006-05": 5,
        "2015-09": 2035,
        "2008-08": 141,
        "2010-10": 517,
        "2017-02": 2268,
        "2014-10": 1685,
        "2014-05": 1731,
        "2015-06": 2217,
        "2018-04": 3037,
        "2005-03": 27,
        "2016-06": 2226,
        "2016-10": 2114,
        "2012-07": 1004,
        "2011-08": 1025,
        "2012-03": 1144,
        "2016-09": 2040,
        "2017-01": 2310,
        "2018-10": 2511,
        "2016-08": 2212,
        "2013-10": 1376,
        "2008-05": 75,
        "2014-06": 1682,
        "2012-09": 997,
        "2012-06": 1028,
        "2010-01": 311,
        "2016-11": 1858,
        "2014-12": 1797,
        "2005-04": 13,
        "2013-05": 1231,
        "2012-10": 919,
        "2016-04": 2458,
        "2018-08": 2756,
        "2018-01": 2989,
        "2015-12": 1862,
        "2013-02": 1068,
        "2018-05": 2837,
        "2011-03": 886,
        "2010-11": 596,
        "2017-11": 2459,
        "2012-11": 899,
        "2011-06": 940,
        "2014-01": 1659,
        "2006-04": 12,
        "2013-11": 1428,
        "2013-04": 1180,
        "2011-12": 860,
        "2011-07": 976,
        "2009-08": 311,
        "2008-12": 118,
        "2012-04": 1073,
        "2005-10": 16,
        "2005-07": 11,
        "2013-06": 1229,
        "2012-05": 946,
        "2010-08": 449,
        "2013-03": 1169,
        "2007-05": 64,
        "2014-11": 1623,
        "2007-06": 65,
        "2009-03": 262,
        "2012-12": 861,
        "2006-07": 22,
        "2008-01": 119,
        "2008-06": 177,
        "2010-07": 430,
        "2009-11": 221,
        "2012-01": 1345,
        "2010-12": 669,
        "2010-05": 289,
        "2010-09": 512,
        "2011-11": 912,
        "2006-08": 11,
        "2008-09": 148,
        "2006-09": 11,
        "2006-11": 31,
        "2005-11": 8,
        "2010-04": 353,
        "2007-07": 75,
        "2009-01": 195,
        "2009-06": 201,
        "2007-01": 27,
        "2008-02": 103,
        "2006-10": 17,
        "2009-04": 242,
        "2006-12": 43,
        "2007-08": 69,
        "2009-09": 241,
        "2010-02": 323,
        "2009-07": 219,
        "2009-12": 247,
        "2008-07": 119,
        "2007-09": 46,
        "2018-12": 2789,
        "2008-04": 101,
        "2009-02": 204,
        "2007-04": 38,
        "2010-06": 309,
        "2019-02": 3017,
        "2007-03": 32,
        "2018-11": 2372,
        "2007-12": 37,
        "2019-01": 2960,
        "2019-05": 2819,
        "2019-03": 3314,
        "2019-07": 2689,
        "2007-02": 23,
        "2019-09": 2650,
        "2019-08": 2891,
        "2019-06": 2954,
        "2008-11": 179,
        "2019-10": 2587,
        "2008-10": 118,
        "2008-03": 77,
        "2019-04": 2788,
        "2019-12": 2327,
        "2007-11": 54,
        "2019-11": 2249,
        "2007-10": 52,
        "2020-01": 2667,
        "2020-04": 1046,
        "2020-02": 2831,
        "2020-03": 1890,
        "2020-07": 1677,
        "2020-05": 1525,
        "2020-06": 1618,
        "2020-12": 1671,
        "2020-09": 1737,
        "2005-06": 6,
        "2020-11": 1636,
        "2021-01": 1992,
        "2021-04": 2265,
        "2020-08": 1782,
        "2021-02": 1969,
        "2021-03": 2460,
        "2021-05": 2274,
        "2021-09": 1721,
        "2020-10": 1863,
        "2021-06": 2106,
        "2021-10": 2005,
        "2021-08": 2031,
        "2021-12": 1993,
        "2021-11": 1930,
        "2022-01": 1306,
        "2021-07": 2072,
        "2006-01": 6,
        "2006-06": 14,
        "2005-09": 4,
        "2005-08": 6,
        "2005-12": 3,
        "2006-03": 2,
        "2006-02": 2
      },
      "stars": {
        "3": 29863,
        "4": 60941,
        "5": 114661,
        "1": 36012,
        "2": 24906
      },
      "city": {
        "Tucson": 248981,
        "Marana": 2909,
        "Oro Valley": 8944,
        "Tuscon": 462,
        "Sahuarita": 1014,
        "Green Valley": 1464,
        "Vail": 834,
        "TUCSON": 61,
        "Mount Lemmon": 548,
        "Valencia West": 5,
        "Catalina": 702,
        "tucson": 164,
        "South Tucson": 39,
        "Drexel Heights": 7,
        "Picture Rocks": 9,
        "Corona De Tucson": 203,
        "Casas Adobes": 17,
        "Corona de Tucson": 20
      },
      "min_date": "2005-02-16 03:23:22",
      "max_date": "2022-01-19 19:48:45",
      "identity": {
        "bytes": 5341868833,
        "mtime_ns": 1642632700000000000,
        "business_sha256": "392280627d83ecdcbff8006bba5db289f8436ef147d5a103b1ace5b54186727f"
      },
      "complete": true,
      "schema": {
        "review_id": "str",
        "user_id": "str",
        "business_id": "str",
        "stars": "float",
        "useful": "int",
        "funny": "int",
        "cool": "int",
        "text": "str",
        "date": "str"
      }
    }
  },
  "cohort": {
    "stage": "main",
    "requested": 30000,
    "sampled_before_near_screen": 30000,
    "retained": 29992,
    "restaurants": 520,
    "cities": 11,
    "date_min": "2015-01-01 00:06:58",
    "date_max": "2021-12-31 23:43:05",
    "conditional_review_inclusion_probability": 0.6688068485821295,
    "business_selection_probability": 0.22463496817671283,
    "selected_business_eligible_reviews": 44856,
    "businesses_selected": 600,
    "source_eligible_businesses": 2671,
    "fingerprint": "dc580c16490848aaabfb8d02fc4354700666a05e60eedf39b22d34fd80fde383",
    "splits": [
      {
        "split": "calibration",
        "unseen": false,
        "n": 2727
      },
      {
        "split": "calibration",
        "unseen": true,
        "n": 617
      },
      {
        "split": "development",
        "unseen": false,
        "n": 3928
      },
      {
        "split": "development",
        "unseen": true,
        "n": 866
      },
      {
        "split": "test",
        "unseen": false,
        "n": 3003
      },
      {
        "split": "test",
        "unseen": true,
        "n": 814
      },
      {
        "split": "train",
        "unseen": false,
        "n": 14819
      },
      {
        "split": "train",
        "unseen": true,
        "n": 3218
      }
    ],
    "near_duplicates": {
      "candidate_comparisons": 16704,
      "matches": [
        [
          5227,
          3837,
          0.9473684210526315
        ],
        [
          6719,
          4119,
          0.9871794871794872
        ],
        [
          10482,
          6198,
          0.9444444444444444
        ],
        [
          11252,
          7695,
          0.8928571428571429
        ],
        [
          12188,
          507,
          0.940677966101695
        ],
        [
          12400,
          11675,
          0.9859154929577465
        ],
        [
          13066,
          771,
          0.9139784946236559
        ],
        [
          13381,
          12028,
          0.9118236472945892
        ],
        [
          14083,
          12361,
          0.9814814814814815
        ],
        [
          14519,
          10731,
          0.8823529411764706
        ],
        [
          15592,
          1899,
          0.9430379746835443
        ],
        [
          15786,
          5453,
          0.9798657718120806
        ],
        [
          15957,
          2836,
          0.8529411764705882
        ],
        [
          16279,
          12536,
          0.9368421052631579
        ],
        [
          16434,
          10799,
          0.8625
        ],
        [
          17738,
          17250,
          0.9489795918367347
        ],
        [
          17762,
          6344,
          0.8859857482185273
        ],
        [
          18256,
          5104,
          0.9130434782608695
        ],
        [
          19134,
          2982,
          0.9281045751633987
        ],
        [
          19191,
          14026,
          0.9661016949152542
        ],
        [
          19605,
          7874,
          0.8518518518518519
        ],
        [
          19830,
          11408,
          0.8873239436619719
        ],
        [
          19836,
          6196,
          0.9527027027027027
        ],
        [
          19911,
          8741,
          0.9852216748768473
        ],
        [
          20479,
          13800,
          0.9426751592356688
        ],
        [
          20869,
          7633,
          0.9660194174757282
        ],
        [
          21607,
          14614,
          0.8695652173913043
        ],
        [
          21607,
          19518,
          0.8922155688622755
        ],
        [
          21637,
          7065,
          0.9090909090909091
        ],
        [
          22366,
          2866,
          0.9809523809523809
        ],
        [
          22757,
          16085,
          0.9822064056939501
        ],
        [
          23755,
          3989,
          0.8944954128440367
        ],
        [
          23812,
          8481,
          0.9730941704035875
        ],
        [
          23943,
          7178,
          0.8867924528301887
        ],
        [
          24256,
          5737,
          0.9051094890510949
        ],
        [
          24813,
          17592,
          0.9044117647058824
        ],
        [
          24870,
          19605,
          0.8888888888888888
        ],
        [
          24968,
          3004,
          0.8947368421052632
        ],
        [
          25380,
          5925,
          0.8990825688073395
        ],
        [
          25423,
          9709,
          0.8785046728971962
        ],
        [
          26024,
          11378,
          0.875
        ],
        [
          26352,
          5923,
          0.9555555555555556
        ],
        [
          26620,
          8541,
          0.8571428571428571
        ],
        [
          26677,
          1118,
          0.8604651162790697
        ],
        [
          27463,
          11958,
          0.9801980198019802
        ],
        [
          27561,
          26030,
          0.94
        ],
        [
          27656,
          11169,
          0.9710144927536232
        ],
        [
          27961,
          26425,
          0.952054794520548
        ],
        [
          28320,
          8550,
          0.8596491228070176
        ],
        [
          28486,
          1934,
          0.873015873015873
        ],
        [
          28829,
          3721,
          0.9692307692307692
        ],
        [
          28893,
          23139,
          0.8547717842323651
        ],
        [
          28893,
          13778,
          0.9666666666666667
        ],
        [
          28901,
          4890,
          0.9254658385093167
        ],
        [
          29146,
          23906,
          0.9341317365269461
        ],
        [
          29420,
          9135,
          0.875
        ],
        [
          29497,
          486,
          0.8909853249475891
        ],
        [
          29918,
          9703,
          0.9483695652173914
        ],
        [
          29919,
          16505,
          0.9801980198019802
        ]
      ],
      "threshold": 0.85,
      "screening": "16 xor-MinHash signatures, 8 bands, last 100 candidates per band; approximate and incomplete",
      "cross_split_removed": 8
    },
    "low_ascii_ratio_count": 1,
    "language_audit": "ASCII-letter heuristic only; not validated language identification",
    "explicit_rating_count": 1175,
    "rating_distribution": {
      "1": 4479,
      "2": 2737,
      "3": 3053,
      "4": 5959,
      "5": 13764
    },
    "city_distribution": {
      "Tucson": 28039,
      "Oro Valley": 1054,
      "Marana": 365,
      "Vail": 218,
      "Catalina": 100,
      "Green Valley": 98,
      "Sahuarita": 90,
      "South Tucson": 12,
      "Casas Adobes": 9,
      "Tuscon": 4,
      "Valencia West": 3
    }
  },
  "best_learned_temporal": {
    "model": "fusion_logistic",
    "split": "test",
    "group": "temporal",
    "n": 3003,
    "macro_f1": 0.7265737418955824,
    "accuracy": 0.8934398934398934,
    "balanced_accuracy": 0.7148176909451762,
    "macro_precision": 0.7825257125984212,
    "macro_recall": 0.7148176909451762,
    "per_class_f1": [
      0.8730904817861339,
      0.35294117647058826,
      0.9536895674300254
    ],
    "confusion_matrix": [
      [
        743,
        22,
        39
      ],
      [
        116,
        66,
        78
      ],
      [
        39,
        26,
        1874
      ]
    ],
    "nll": 0.29707293605486096,
    "brier": 0.15974022969997972,
    "ece": 0.008295886354562566,
    "reliability_bins": [
      {
        "bin": 3,
        "n": 13,
        "accuracy": 0.38461538461538464,
        "confidence": 0.37775216409015666
      },
      {
        "bin": 4,
        "n": 72,
        "accuracy": 0.4861111111111111,
        "confidence": 0.45853405969300337
      },
      {
        "bin": 5,
        "n": 145,
        "accuracy": 0.5103448275862069,
        "confidence": 0.5486148075875777
      },
      {
        "bin": 6,
        "n": 172,
        "accuracy": 0.6627906976744186,
        "confidence": 0.65255498722865
      },
      {
        "bin": 7,
        "n": 199,
        "accuracy": 0.7638190954773869,
        "confidence": 0.7551933455832421
      },
      {
        "bin": 8,
        "n": 309,
        "accuracy": 0.8187702265372169,
        "confidence": 0.8559728571425596
      },
      {
        "bin": 9,
        "n": 2093,
        "accuracy": 0.9794553272814143,
        "confidence": 0.9783488051739307
      }
    ],
    "auroc_ovr_macro": 0.946280263019944,
    "selective": {
      "calibration_threshold": 0.785936713218689,
      "calibration_target_coverage": 0.8,
      "test_coverage": 0.8128538128538129,
      "test_error": 0.0454731667349447,
      "aurc": 0.020598509551517475,
      "risk_coverage": [
        {
          "coverage": 0.000333000333000333,
          "risk": 0.0
        },
        {
          "coverage": 0.010323010323010324,
          "risk": 0.0
        },
        {
          "coverage": 0.020313020313020312,
          "risk": 0.0
        },
        {
          "coverage": 0.030303030303030304,
          "risk": 0.0
        },
        {
          "coverage": 0.040626040626040624,
          "risk": 0.0
        },
        {
          "coverage": 0.050616050616050616,
          "risk": 0.0
        },
        {
          "coverage": 0.06060606060606061,
          "risk": 0.0
        },
        {
          "coverage": 0.07092907092907093,
          "risk": 0.0
        },
        {
          "coverage": 0.08091908091908091,
          "risk": 0.0
        },
        {
          "coverage": 0.09090909090909091,
          "risk": 0.0
        },
        {
          "coverage": 0.10123210123210123,
          "risk": 0.0
        },
        {
          "coverage": 0.11122211122211122,
          "risk": 0.0
        },
        {
          "coverage": 0.12121212121212122,
          "risk": 0.0
        },
        {
          "coverage": 0.13153513153513152,
          "risk": 0.0
        },
        {
          "coverage": 0.14152514152514153,
          "risk": 0.0
        },
        {
          "coverage": 0.15151515151515152,
          "risk": 0.0
        },
        {
          "coverage": 0.16183816183816183,
          "risk": 0.0
        },
        {
          "coverage": 0.17182817182817184,
          "risk": 0.0
        },
        {
          "coverage": 0.18181818181818182,
          "risk": 0.0
        },
        {
          "coverage": 0.19214119214119213,
          "risk": 0.0
        },
        {
          "coverage": 0.20213120213120214,
          "risk": 0.0
        },
        {
          "coverage": 0.21212121212121213,
          "risk": 0.0
        },
        {
          "coverage": 0.22244422244422243,
          "risk": 0.0014970059880239522
        },
        {
          "coverage": 0.23243423243423245,
          "risk": 0.0014326647564469914
        },
        {
          "coverage": 0.24242424242424243,
          "risk": 0.0013736263736263737
        },
        {
          "coverage": 0.25274725274725274,
          "risk": 0.0013175230566534915
        },
        {
          "coverage": 0.2627372627372627,
          "risk": 0.0012674271229404308
        },
        {
          "coverage": 0.2727272727272727,
          "risk": 0.001221001221001221
        },
        {
          "coverage": 0.28305028305028307,
          "risk": 0.001176470588235294
        },
        {
          "coverage": 0.29304029304029305,
          "risk": 0.0011363636363636363
        },
        {
          "coverage": 0.30303030303030304,
          "risk": 0.001098901098901099
        },
        {
          "coverage": 0.31335331335331335,
          "risk": 0.0021253985122210413
        },
        {
          "coverage": 0.32334332334332333,
          "risk": 0.0020597322348094747
        },
        {
          "coverage": 0.3333333333333333,
          "risk": 0.001998001998001998
        },
        {
          "coverage": 0.3433233433233433,
          "risk": 0.0019398642095053346
        },
        {
          "coverage": 0.35364635364635366,
          "risk": 0.0018832391713747645
        },
        {
          "coverage": 0.36363636363636365,
          "risk": 0.0018315018315018315
        },
        {
          "coverage": 0.37362637362637363,
          "risk": 0.0017825311942959
        },
        {
          "coverage": 0.38394938394938394,
          "risk": 0.0017346053772766695
        },
        {
          "coverage": 0.3939393939393939,
          "risk": 0.0016906170752324597
        },
        {
          "coverage": 0.4039294039294039,
          "risk": 0.00247320692497939
        },
        {
          "coverage": 0.41425241425241427,
          "risk": 0.002411575562700965
        },
        {
          "coverage": 0.42424242424242425,
          "risk": 0.003924646781789639
        },
        {
          "coverage": 0.43423243423243424,
          "risk": 0.004601226993865031
        },
        {
          "coverage": 0.44455544455544455,
          "risk": 0.0044943820224719105
        },
        {
          "coverage": 0.45454545454545453,
          "risk": 0.005128205128205128
        },
        {
          "coverage": 0.4645354645354645,
          "risk": 0.0064516129032258064
        },
        {
          "coverage": 0.4748584748584749,
          "risk": 0.006311360448807854
        },
        {
          "coverage": 0.48484848484848486,
          "risk": 0.007554945054945055
        },
        {
          "coverage": 0.49483849483849485,
          "risk": 0.008075370121130552
        },
        {
          "coverage": 0.5051615051615052,
          "risk": 0.008569545154911009
        },
        {
          "coverage": 0.5151515151515151,
          "risk": 0.00904977375565611
        },
        {
          "coverage": 0.5251415251415251,
          "risk": 0.010145846544071021
        },
        {
          "coverage": 0.5354645354645354,
          "risk": 0.010572139303482588
        },
        {
          "coverage": 0.5454545454545454,
          "risk": 0.010378510378510378
        },
        {
          "coverage": 0.5554445554445554,
          "risk": 0.011390887290167866
        },
        {
          "coverage": 0.5657675657675658,
          "risk": 0.012948793407886992
        },
        {
          "coverage": 0.5757575757575758,
          "risk": 0.013302486986697512
        },
        {
          "coverage": 0.5857475857475858,
          "risk": 0.014781125639567936
        },
        {
          "coverage": 0.5960705960705961,
          "risk": 0.015083798882681564
        },
        {
          "coverage": 0.6060606060606061,
          "risk": 0.014835164835164835
        },
        {
          "coverage": 0.6160506160506161,
          "risk": 0.014594594594594595
        },
        {
          "coverage": 0.6263736263736264,
          "risk": 0.01541733120680489
        },
        {
          "coverage": 0.6363636363636364,
          "risk": 0.016221873364730507
        },
        {
          "coverage": 0.6463536463536463,
          "risk": 0.01751674394641937
        },
        {
          "coverage": 0.6566766566766566,
          "risk": 0.019269776876267748
        },
        {
          "coverage": 0.6666666666666666,
          "risk": 0.01948051948051948
        },
        {
          "coverage": 0.6766566766566766,
          "risk": 0.019192913385826772
        },
        {
          "coverage": 0.6866466866466866,
          "risk": 0.019398642095053348
        },
        {
          "coverage": 0.696969696969697,
          "risk": 0.020544672718585764
        },
        {
          "coverage": 0.706959706959707,
          "risk": 0.02166745171926519
        },
        {
          "coverage": 0.716949716949717,
          "risk": 0.024616813748258245
        },
        {
          "coverage": 0.7272727272727273,
          "risk": 0.027014652014652016
        },
        {
          "coverage": 0.7372627372627373,
          "risk": 0.028455284552845527
        },
        {
          "coverage": 0.7472527472527473,
          "risk": 0.029857397504456328
        },
        {
          "coverage": 0.7575757575757576,
          "risk": 0.03120879120879121
        },
        {
          "coverage": 0.7675657675657676,
          "risk": 0.03383947939262473
        },
        {
          "coverage": 0.7775557775557775,
          "risk": 0.035974304068522485
        },
        {
          "coverage": 0.7878787878787878,
          "risk": 0.03803888419273035
        },
        {
          "coverage": 0.7978687978687978,
          "risk": 0.04006677796327212
        },
        {
          "coverage": 0.8078588078588078,
          "risk": 0.04410552349546579
        },
        {
          "coverage": 0.8181818181818182,
          "risk": 0.04802604802604803
        },
        {
          "coverage": 0.8281718281718282,
          "risk": 0.04905508644953759
        },
        {
          "coverage": 0.8381618381618382,
          "risk": 0.050059594755661505
        },
        {
          "coverage": 0.8484848484848485,
          "risk": 0.05180533751962323
        },
        {
          "coverage": 0.8584748584748585,
          "risk": 0.054693560899922423
        },
        {
          "coverage": 0.8684648684648685,
          "risk": 0.05674846625766871
        },
        {
          "coverage": 0.8787878787878788,
          "risk": 0.059113300492610835
        },
        {
          "coverage": 0.8887778887778888,
          "risk": 0.061446234544773326
        },
        {
          "coverage": 0.8987678987678988,
          "risk": 0.06483882919599852
        },
        {
          "coverage": 0.9090909090909091,
          "risk": 0.06776556776556776
        },
        {
          "coverage": 0.919080919080919,
          "risk": 0.07101449275362319
        },
        {
          "coverage": 0.929070929070929,
          "risk": 0.07562724014336918
        },
        {
          "coverage": 0.9393939393939394,
          "risk": 0.0794044665012407
        },
        {
          "coverage": 0.9493839493839494,
          "risk": 0.08418098912662224
        },
        {
          "coverage": 0.9593739593739594,
          "risk": 0.08851093370357514
        },
        {
          "coverage": 0.9696969696969697,
          "risk": 0.09409340659340659
        },
        {
          "coverage": 0.9796869796869797,
          "risk": 0.09755268524813053
        },
        {
          "coverage": 0.9896769896769897,
          "risk": 0.10228802153432032
        },
        {
          "coverage": 1.0,
          "risk": 0.10656010656010656
        }
      ],
      "per_class": [
        {
          "class": 0,
          "n": 804,
          "retained": 592,
          "error": 0.018581081081081082
        },
        {
          "class": 1,
          "n": 260,
          "retained": 95,
          "error": 0.8947368421052632
        },
        {
          "class": 2,
          "n": 1939,
          "retained": 1754,
          "error": 0.00855188141391106
        }
      ]
    },
    "uncalibrated": {
      "n": 3003,
      "macro_f1": 0.7265737418955824,
      "accuracy": 0.8934398934398934,
      "balanced_accuracy": 0.7148176909451762,
      "macro_precision": 0.7825257125984212,
      "macro_recall": 0.7148176909451762,
      "per_class_f1": [
        0.8730904817861339,
        0.35294117647058826,
        0.9536895674300254
      ],
      "confusion_matrix": [
        [
          743,
          22,
          39
        ],
        [
          116,
          66,
          78
        ],
        [
          39,
          26,
          1874
        ]
      ],
      "nll": 0.2977479876039059,
      "brier": 0.15986226659275,
      "ece": 0.010591273126362499,
      "reliability_bins": [
        {
          "bin": 3,
          "n": 17,
          "accuracy": 0.4117647058823529,
          "confidence": 0.3791260901463912
        },
        {
          "bin": 4,
          "n": 85,
          "accuracy": 0.47058823529411764,
          "confidence": 0.46008591883502786
        },
        {
          "bin": 5,
          "n": 162,
          "accuracy": 0.5493827160493827,
          "confidence": 0.5477463812318993
        },
        {
          "bin": 6,
          "n": 184,
          "accuracy": 0.6847826086956522,
          "confidence": 0.6495903421136081
        },
        {
          "bin": 7,
          "n": 225,
          "accuracy": 0.7733333333333333,
          "confidence": 0.7518161864291942
        },
        {
          "bin": 8,
          "n": 345,
          "accuracy": 0.8724637681159421,
          "confidence": 0.8546621694360949
        },
        {
          "bin": 9,
          "n": 1985,
          "accuracy": 0.980352644836272,
          "confidence": 0.9739875733287529
        }
      ],
      "auroc_ovr_macro": 0.9461447485768639
    }
  },
  "weakest_overall": "majority; weakest learned word naive Bayes",
  "business_recomputed_rows": 166,
  "adaptation_costs": [
    {
      "policy": "drift_recalibrate",
      "updates": 0,
      "labels": 0
    },
    {
      "policy": "drift_recent_only",
      "updates": 0,
      "labels": 0
    },
    {
      "policy": "drift_update",
      "updates": 0,
      "labels": 0
    },
    {
      "policy": "frozen",
      "updates": 0,
      "labels": 0
    },
    {
      "policy": "periodic",
      "updates": 2,
      "labels": 1000
    }
  ],
  "topic_quality": [
    {
      "method": "lda",
      "diversity": 0.7,
      "coherence": -1.8259762743258345
    },
    {
      "method": "nmf",
      "diversity": 0.8375,
      "coherence": -1.937420612511178
    },
    {
      "method": "contextual_ctfidf",
      "diversity": 0.5875,
      "coherence": -1.6880100459933671
    }
  ],
  "class_failure": [
    {
      "model": "word_logistic",
      "confidence_method": "maximum_probability",
      "group": "temporal",
      "test_n": 3003,
      "calibration_threshold": 0.7836620807647705,
      "test_coverage": 0.8105228105228105,
      "test_selective_error": 0.04847986852917009,
      "full_error": 0.11655011655011654,
      "aurc": 0.023276933644210546,
      "error_at_exact_80pct_test_ranking": 0.04746044962531224,
      "error_cluster_ci95": [
        0.0390386028700731,
        0.057825819979168774
      ],
      "coverage_cluster_ci95": [
        0.7945688872732112,
        0.8257096487917719
      ],
      "restaurants": 284,
      "per_class": [
        {
          "class": 0,
          "n": 804,
          "accepted": 569,
          "coverage": 0.7077114427860697,
          "error": 0.029876977152899824,
          "error_cluster_ci95": [
            0.01697641280620907,
            0.04423611111111111
          ],
          "coverage_cluster_ci95": [
            0.6750932718980205,
            0.7396103765623117
          ],
          "restaurants": 225
        },
        {
          "class": 1,
          "n": 260,
          "accepted": 99,
          "coverage": 0.38076923076923075,
          "error": 0.9292929292929293,
          "error_cluster_ci95": [
            0.875,
            0.9775343320848938
          ],
          "coverage_cluster_ci95": [
            0.31599930555555555,
            0.44526560659599523
          ],
          "restaurants": 127
        },
        {
          "class": 2,
          "n": 1939,
          "accepted": 1766,
          "coverage": 0.9107787519339866,
          "error": 0.005096262740656852,
          "error_cluster_ci95": [
            0.002104823645753214,
            0.008790261928084258
          ],
          "coverage_cluster_ci95": [
            0.8962765262714009,
            0.9229181090984057
          ],
          "restaurants": 239
        }
      ],
      "empirical_calibration_error_targets": [
        {
          "target_calibration_error": 0.1,
          "calibration_selected_threshold": 0.4920973777770996,
          "test_coverage": 0.973026973026973,
          "test_error": 0.10438056125941136
        },
        {
          "target_calibration_error": 0.2,
          "calibration_selected_threshold": 0.35393762588500977,
          "test_coverage": 1.0,
          "test_error": 0.11655011655011654
        }
      ]
    }
  ],
  "weaknesses": [
    "Phase1 final data already inspected: exploratory reuse only",
    "Forecast baseline historical mean weights observed quarters equally, not reviews",
    "Business evaluation conditions on future support",
    "Forecast NLP calibrator uses2020 labels: only forecasts after2020 are deployable",
    "SVM calibration can change decisions",
    "Metric bootstrap percentile intervals and centered bootstrap p values are not exact inversions",
    "Some MLP/NMF fits reached fixed iteration caps",
    "Existing annotation template reveals model predictions: new blinded study required",
    "Existing newer-head window ablation inactive because drift never triggered",
    "No additional encoders cached; dependency/access must be demonstrated"
  ]
}

The audit recomputed prediction-based metrics and future-quarter targets without rewriting Phase1 evidence. Phase1 best-model comparisons and temporal degradation are conditional on that original design. Its historical business average equally weighted observed quarters since2019; Phase2 adds a cumulative review-weighted baseline from2015. Phase1 future-support filtering defines a selected evaluation population.
