# Exploratory subgroup and time-block sensitivity

Owner-only local research evidence. Sharing requires applicable permission.

```json
{
  "status": "executed exploratory robustness diagnostics",
  "subgroups": [
    {
      "subgroup": "no_explicit_rating_expression",
      "encoder": "minilm",
      "status": "exploratory sensitivity",
      "reviews": 1032,
      "restaurants": 338,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": 0.01712966348282104,
      "macro_difference_ci95": [
        0.0001928199775369177,
        0.0399541436340546
      ],
      "mean_class_f1_difference": [
        0.00877705888482013,
        0.03059552250418625,
        0.012016409059456742
      ],
      "class_difference_ci95": [
        [
          -0.0007601906851351554,
          0.019647965591654014
        ],
        [
          -0.018314001850751053,
          0.09487310517895622
        ],
        [
          0.003222503493756703,
          0.02131128174580462
        ]
      ],
      "seed_macro_differences": [
        0.01780300340504659,
        0.01503439303988463,
        0.01855159400353168
      ],
      "centered_bootstrap_p": 0.08391608391608392,
      "class_centered_bootstrap_p": [
        0.0899100899100899,
        0.2897102897102897,
        0.01098901098901099
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    },
    {
      "subgroup": "no_explicit_rating_expression",
      "encoder": "e5",
      "status": "exploratory sensitivity",
      "reviews": 1032,
      "restaurants": 338,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": 0.017540471658647538,
      "macro_difference_ci95": [
        -0.004410100330971666,
        0.04347683208565837
      ],
      "mean_class_f1_difference": [
        -0.00402324438711706,
        0.051210833560846235,
        0.005433825802213447
      ],
      "class_difference_ci95": [
        [
          -0.010845145976934655,
          0.003096947523711581
        ],
        [
          -0.009275877163541384,
          0.11979389066372388
        ],
        [
          -0.0029233293068996764,
          0.015370292279559553
        ]
      ],
      "seed_macro_differences": [
        0.028514140912520247,
        0.018914681071425354,
        0.005192592991997591
      ],
      "centered_bootstrap_p": 0.15884115884115885,
      "class_centered_bootstrap_p": [
        0.2777222777222777,
        0.12287712287712288,
        0.25374625374625376
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    },
    {
      "subgroup": "no_explicit_rating_expression",
      "encoder": "bge",
      "status": "exploratory sensitivity",
      "reviews": 1032,
      "restaurants": 338,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": 0.008335055132194766,
      "macro_difference_ci95": [
        -0.004987397602959569,
        0.023111710944586722
      ],
      "mean_class_f1_difference": [
        -0.005354062751959117,
        0.03065134099616858,
        -0.00029211284762516626
      ],
      "class_difference_ci95": [
        [
          -0.010329192264024449,
          -0.0006309585470911529
        ],
        [
          -0.007438401798837375,
          0.0736821757850364
        ],
        [
          -0.003386236702654068,
          0.0033786383466849557
        ]
      ],
      "seed_macro_differences": [
        0.0,
        0.009925429248702433,
        0.015079736147881828
      ],
      "centered_bootstrap_p": 0.26673326673326675,
      "class_centered_bootstrap_p": [
        0.029970029970029972,
        0.14385614385614387,
        0.8661338661338661
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    },
    {
      "subgroup": "explicit_rating_expression",
      "encoder": "minilm",
      "status": "exploratory sensitivity",
      "reviews": 33,
      "restaurants": 32,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": -0.02215821812596006,
      "macro_difference_ci95": [
        -0.05119447470346164,
        0.0
      ],
      "mean_class_f1_difference": [
        -0.04147465437788019,
        0.0,
        -0.024999999999999984
      ],
      "class_difference_ci95": [
        [
          -0.10106837606837606,
          0.0
        ],
        [
          0.0,
          0.0
        ],
        [
          -0.05833403479236814,
          0.0
        ]
      ],
      "seed_macro_differences": [
        0.0,
        0.0,
        -0.06647465437788025
      ],
      "centered_bootstrap_p": 0.0899100899100899,
      "class_centered_bootstrap_p": [
        0.11188811188811189,
        1.0,
        0.0939060939060939
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    },
    {
      "subgroup": "explicit_rating_expression",
      "encoder": "e5",
      "status": "exploratory sensitivity",
      "reviews": 33,
      "restaurants": 32,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": -0.011055446942543701,
      "macro_difference_ci95": [
        -0.030876308014788398,
        0.00457063366674349
      ],
      "mean_class_f1_difference": [
        -0.06327386770935158,
        0.0,
        0.03010752688172047
      ],
      "class_difference_ci95": [
        [
          -0.14189764282238895,
          0.0
        ],
        [
          0.0,
          0.0
        ],
        [
          0.0,
          0.1028663594470046
        ]
      ],
      "seed_macro_differences": [
        -0.02356630824372763,
        -0.01079749103942651,
        0.0011974584555228818
      ],
      "centered_bootstrap_p": 0.24575424575424576,
      "class_centered_bootstrap_p": [
        0.1038961038961039,
        1.0,
        0.5524475524475524
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    },
    {
      "subgroup": "explicit_rating_expression",
      "encoder": "bge",
      "status": "exploratory sensitivity",
      "reviews": 33,
      "restaurants": 32,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": -0.018502507462462958,
      "macro_difference_ci95": [
        -0.04492122749078147,
        -0.000659753716943277
      ],
      "mean_class_f1_difference": [
        -0.03043336591723685,
        0.0,
        -0.025074156470152025
      ],
      "class_difference_ci95": [
        [
          -0.06665979042060133,
          0.0
        ],
        [
          0.0,
          0.0
        ],
        [
          -0.09496030655570127,
          0.02086805555555552
        ]
      ],
      "seed_macro_differences": [
        0.0,
        -0.03189641127627785,
        -0.023611111111111138
      ],
      "centered_bootstrap_p": 0.09090909090909091,
      "class_centered_bootstrap_p": [
        0.08591408591408592,
        1.0,
        0.35364635364635366
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    },
    {
      "subgroup": "short_reviews_up_to50_words",
      "encoder": "minilm",
      "status": "exploratory sensitivity",
      "reviews": 481,
      "restaurants": 240,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": 0.010482959485188228,
      "macro_difference_ci95": [
        -0.010911439844283282,
        0.04423724283309729
      ],
      "mean_class_f1_difference": [
        -0.0020939033309564183,
        0.028664302600472803,
        0.004878479186048297
      ],
      "class_difference_ci95": [
        [
          -0.018454859069226483,
          0.014736769905439125
        ],
        [
          -0.02547380478927183,
          0.12658722509968623
        ],
        [
          -0.0038193662905536383,
          0.014620802645000213
        ]
      ],
      "seed_macro_differences": [
        0.008271662799883894,
        0.012223674177433419,
        0.010953541478247342
      ],
      "centered_bootstrap_p": 0.5334665334665335,
      "class_centered_bootstrap_p": [
        0.7872127872127872,
        0.6223776223776224,
        0.2837162837162837
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    },
    {
      "subgroup": "short_reviews_up_to50_words",
      "encoder": "e5",
      "status": "exploratory sensitivity",
      "reviews": 481,
      "restaurants": 240,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": 0.017395747492067893,
      "macro_difference_ci95": [
        -0.015051692594585556,
        0.059627263730326535
      ],
      "mean_class_f1_difference": [
        -0.004144049105423986,
        0.054039097484533304,
        0.0022921940970943577
      ],
      "class_difference_ci95": [
        [
          -0.011109521589097768,
          0.002544399708845788
        ],
        [
          -0.03586798928860925,
          0.1744130042197758
        ],
        [
          -0.005439632557925382,
          0.010483178319923691
        ]
      ],
      "seed_macro_differences": [
        0.021430518678039467,
        0.01694932991886866,
        0.013807393879295415
      ],
      "centered_bootstrap_p": 0.34665334665334663,
      "class_centered_bootstrap_p": [
        0.23276723276723277,
        0.3086913086913087,
        0.5564435564435565
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    },
    {
      "subgroup": "short_reviews_up_to50_words",
      "encoder": "bge",
      "status": "exploratory sensitivity",
      "reviews": 481,
      "restaurants": 240,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": 0.000336335345781104,
      "macro_difference_ci95": [
        -0.021632258834876083,
        0.0192023954714942
      ],
      "mean_class_f1_difference": [
        -0.007283900585206522,
        0.009366065266686393,
        -0.0010731586441365588
      ],
      "class_difference_ci95": [
        [
          -0.01781508395127573,
          0.002351699002493471
        ],
        [
          -0.048627869887235026,
          0.061409913229714494
        ],
        [
          -0.004508655676914768,
          0.002010837043199922
        ]
      ],
      "seed_macro_differences": [
        0.0,
        0.007820984768469041,
        -0.00681197873112549
      ],
      "centered_bootstrap_p": 0.971028971028971,
      "class_centered_bootstrap_p": [
        0.15684315684315683,
        0.7082917082917083,
        0.4995004995004995
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    },
    {
      "subgroup": "long_reviews_over200_words",
      "encoder": "minilm",
      "status": "exploratory sensitivity",
      "reviews": 60,
      "restaurants": 46,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": 0.027097408709734774,
      "macro_difference_ci95": [
        0.004554695551855328,
        0.057346343431869756
      ],
      "mean_class_f1_difference": [
        0.029496069069889403,
        0.0,
        0.051796157059314916
      ],
      "class_difference_ci95": [
        [
          0.0021799952343714048,
          0.06336925877857087
        ],
        [
          0.0,
          0.0
        ],
        [
          0.006461710240935149,
          0.11730049555707449
        ]
      ],
      "seed_macro_differences": [
        0.03648484935034635,
        0.03648484935034635,
        0.008322527428511584
      ],
      "centered_bootstrap_p": 0.04995004995004995,
      "class_centered_bootstrap_p": [
        0.06693306693306693,
        1.0,
        0.06293706293706294
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    },
    {
      "subgroup": "long_reviews_over200_words",
      "encoder": "e5",
      "status": "exploratory sensitivity",
      "reviews": 60,
      "restaurants": 46,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": -0.014574898785425117,
      "macro_difference_ci95": [
        -0.06753086419753085,
        0.023707295530824943
      ],
      "mean_class_f1_difference": [
        0.0,
        -0.06666666666666671,
        0.022941970310391357
      ],
      "class_difference_ci95": [
        [
          0.0,
          0.0
        ],
        [
          -0.2666666666666666,
          0.0
        ],
        [
          0.0,
          0.08891321044546839
        ]
      ],
      "seed_macro_differences": [
        -0.014574898785425172,
        -0.014574898785425172,
        -0.014574898785425172
      ],
      "centered_bootstrap_p": 0.7092907092907093,
      "class_centered_bootstrap_p": [
        1.0,
        0.7102897102897103,
        0.5524475524475524
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    },
    {
      "subgroup": "long_reviews_over200_words",
      "encoder": "bge",
      "status": "exploratory sensitivity",
      "reviews": 60,
      "restaurants": 46,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": -0.003073924126555704,
      "macro_difference_ci95": [
        -0.008319153169365257,
        0.0
      ],
      "mean_class_f1_difference": [
        -0.009221772379667112,
        0.0,
        0.0
      ],
      "class_difference_ci95": [
        [
          -0.024957459508095775,
          0.0
        ],
        [
          0.0,
          0.0
        ],
        [
          0.0,
          0.0
        ]
      ],
      "seed_macro_differences": [
        0.0,
        0.0,
        -0.009221772379667037
      ],
      "centered_bootstrap_p": 0.22577422577422576,
      "class_centered_bootstrap_p": [
        0.22577422577422576,
        1.0,
        1.0
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    },
    {
      "subgroup": "no_reviewer_hash_overlap_with_previous_cohorts",
      "encoder": "minilm",
      "status": "exploratory sensitivity",
      "reviews": 547,
      "restaurants": 262,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": -0.0019598346622781548,
      "macro_difference_ci95": [
        -0.020575933749267028,
        0.010677122449655631
      ],
      "mean_class_f1_difference": [
        0.00629358102629655,
        -0.020184520184520188,
        0.008011435171389173
      ],
      "class_difference_ci95": [
        [
          -0.005154796019135058,
          0.0199582391126826
        ],
        [
          -0.07238636363636362,
          0.0
        ],
        [
          -0.003664170389523084,
          0.02156681684389878
        ]
      ],
      "seed_macro_differences": [
        -0.0015288326370277439,
        0.002341009356247481,
        -0.006691680706054304
      ],
      "centered_bootstrap_p": 0.8051948051948052,
      "class_centered_bootstrap_p": [
        0.3086913086913087,
        0.5044955044955045,
        0.20279720279720279
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    },
    {
      "subgroup": "no_reviewer_hash_overlap_with_previous_cohorts",
      "encoder": "e5",
      "status": "exploratory sensitivity",
      "reviews": 547,
      "restaurants": 262,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": 0.00944473137048961,
      "macro_difference_ci95": [
        -0.03532291967657727,
        0.05651308852304509
      ],
      "mean_class_f1_difference": [
        -0.010033512561152999,
        0.0330026455026455,
        0.005365061169976333
      ],
      "class_difference_ci95": [
        [
          -0.019777955725114663,
          -0.0012104467556806613
        ],
        [
          -0.09378381681973427,
          0.16456598790499716
        ],
        [
          -0.004070424643122182,
          0.015375963730065258
        ]
      ],
      "seed_macro_differences": [
        0.012301820250638196,
        0.021534195706015447,
        -0.005501821845184995
      ],
      "centered_bootstrap_p": 0.6953046953046953,
      "class_centered_bootstrap_p": [
        0.03496503496503497,
        0.6243756243756243,
        0.26973026973026976
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    },
    {
      "subgroup": "no_reviewer_hash_overlap_with_previous_cohorts",
      "encoder": "bge",
      "status": "exploratory sensitivity",
      "reviews": 547,
      "restaurants": 262,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": -0.0015932419977978428,
      "macro_difference_ci95": [
        -0.02442224671238584,
        0.02413337048915445
      ],
      "mean_class_f1_difference": [
        -0.006847745323090108,
        0.006060606060606062,
        -0.0039925867309094825
      ],
      "class_difference_ci95": [
        [
          -0.012137145147178735,
          -0.0018297590641510211
        ],
        [
          -0.059824917983823514,
          0.07986490520973279
        ],
        [
          -0.008780210413866046,
          0.0004357288460871323
        ]
      ],
      "seed_macro_differences": [
        0.0,
        -0.003658783914619157,
        -0.001120942078774223
      ],
      "centered_bootstrap_p": 0.9020979020979021,
      "class_centered_bootstrap_p": [
        0.012987012987012988,
        0.8731268731268731,
        0.08291708291708291
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    },
    {
      "subgroup": "reviewer_hash_overlap_with_previous_cohorts",
      "encoder": "minilm",
      "status": "exploratory sensitivity",
      "reviews": 518,
      "restaurants": 251,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": 0.025117999979600836,
      "macro_difference_ci95": [
        0.0019905793063573728,
        0.051343900297904935
      ],
      "mean_class_f1_difference": [
        0.008396911155435912,
        0.05362401988908013,
        0.013333068894286463
      ],
      "class_difference_ci95": [
        [
          -0.006846254455022316,
          0.025401047118705257
        ],
        [
          -0.008002973696543422,
          0.12926187364678793
        ],
        [
          0.0008506495406844926,
          0.026962817892964758
        ]
      ],
      "seed_macro_differences": [
        0.027180970006603244,
        0.020797923111859906,
        0.027375106820339168
      ],
      "centered_bootstrap_p": 0.04595404595404595,
      "class_centered_bootstrap_p": [
        0.3146853146853147,
        0.11688311688311688,
        0.05094905094905095
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    },
    {
      "subgroup": "reviewer_hash_overlap_with_previous_cohorts",
      "encoder": "e5",
      "status": "exploratory sensitivity",
      "reviews": 518,
      "restaurants": 251,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": 0.02093492561268066,
      "macro_difference_ci95": [
        -0.004487931654463088,
        0.05089280431779692
      ],
      "mean_class_f1_difference": [
        0.0004601652782804481,
        0.055915380596004795,
        0.006429230963756731
      ],
      "class_difference_ci95": [
        [
          -0.012407434291200623,
          0.014510603834941325
        ],
        [
          -0.01241103685113234,
          0.13828442779129071
        ],
        [
          -0.00678313115235092,
          0.020890163915645146
        ]
      ],
      "seed_macro_differences": [
        0.03345426458900069,
        0.017666288601437152,
        0.011684223647604242
      ],
      "centered_bootstrap_p": 0.14285714285714285,
      "class_centered_bootstrap_p": [
        0.9370629370629371,
        0.13686313686313686,
        0.3806193806193806
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    },
    {
      "subgroup": "reviewer_hash_overlap_with_previous_cohorts",
      "encoder": "bge",
      "status": "exploratory sensitivity",
      "reviews": 518,
      "restaurants": 251,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": 0.011221105805802935,
      "macro_difference_ci95": [
        -0.006838979994924306,
        0.029437945396041318
      ],
      "mean_class_f1_difference": [
        -0.00503691448846381,
        0.03710348134491855,
        0.0015967505609540595
      ],
      "class_difference_ci95": [
        [
          -0.01455455031064443,
          0.0037411153695265584
        ],
        [
          -0.009894701337009551,
          0.08775917004559004
        ],
        [
          -0.004031403524595548,
          0.006831647570418932
        ]
      ],
      "seed_macro_differences": [
        0.0,
        0.01275061415339751,
        0.02091270326401129
      ],
      "centered_bootstrap_p": 0.2097902097902098,
      "class_centered_bootstrap_p": [
        0.2707292707292707,
        0.13786213786213786,
        0.5744255744255744
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews."
    }
  ],
  "time_block_sensitivity": [
    {
      "encoder": "minilm",
      "time_blocks": 4,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": 0.016165313048950098,
      "macro_difference_ci95": [
        -0.0009133618564012984,
        0.030822316341252737
      ],
      "mean_class_f1_difference": [
        0.0071478342650177495,
        0.030467922421177074,
        0.010880182460655474
      ],
      "class_difference_ci95": [
        [
          -0.004371453710880287,
          0.016105746735905258
        ],
        [
          -0.0006738144598286006,
          0.05777847213515728
        ],
        [
          -0.001169689942215039,
          0.024838553413819315
        ]
      ],
      "seed_macro_differences": [
        0.017521803687376547,
        0.014786972605123072,
        0.016187162854350734
      ],
      "centered_bootstrap_p": 0.03396603396603397,
      "class_centered_bootstrap_p": [
        0.2137862137862138,
        0.03396603396603397,
        0.0899100899100899
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews.",
      "resampling_blocks": 4,
      "limitation": "Only four calendar-quarter blocks; this is a coarse sensitivity, not a reliable long-series interval or two-way cluster estimator."
    },
    {
      "encoder": "e5",
      "time_blocks": 4,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": 0.01642328790660839,
      "macro_difference_ci95": [
        -0.010419065248308884,
        0.047644265706684424
      ],
      "mean_class_f1_difference": [
        -0.006126952952023257,
        0.049276673520781966,
        0.0061201431510664595
      ],
      "class_difference_ci95": [
        [
          -0.013487954533634014,
          0.0018859459171713204
        ],
        [
          -0.02866060046928461,
          0.1350823659480376
        ],
        [
          0.002108035841011676,
          0.009250143472602779
        ]
      ],
      "seed_macro_differences": [
        0.02614037139006664,
        0.017712975350455573,
        0.005416516979302788
      ],
      "centered_bootstrap_p": 0.28771228771228774,
      "class_centered_bootstrap_p": [
        0.13686313686313686,
        0.26573426573426573,
        0.000999000999000999
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews.",
      "resampling_blocks": 4,
      "limitation": "Only four calendar-quarter blocks; this is a coarse sensitivity, not a reliable long-series interval or two-way cluster estimator."
    },
    {
      "encoder": "bge",
      "time_blocks": 4,
      "fixed_seeds": 3,
      "replicates": 1000,
      "mean_macro_f1_difference": 0.006860044862539647,
      "macro_difference_ci95": [
        -0.0058783509861539554,
        0.018473334099974894
      ],
      "mean_class_f1_difference": [
        -0.006248999010524152,
        0.027784252387086223,
        -0.0009551187889431286
      ],
      "class_difference_ci95": [
        [
          -0.010869703338259429,
          -0.0018015131699048819
        ],
        [
          -0.005753582892404278,
          0.061623699683401166
        ],
        [
          -0.0052044406862878185,
          0.004179480595519573
        ]
      ],
      "seed_macro_differences": [
        0.0,
        0.007834991791759283,
        0.012745142795859699
      ],
      "centered_bootstrap_p": 0.34565434565434566,
      "class_centered_bootstrap_p": [
        0.004995004995004995,
        0.12687312687312688,
        0.6573426573426573
      ],
      "interpretation": "Each restaurant draw is shared across seeds and both models; seed results are averaged within the draw, never stacked as independent reviews.",
      "resampling_blocks": 4,
      "limitation": "Only four calendar-quarter blocks; this is a coarse sensitivity, not a reliable long-series interval or two-way cluster estimator."
    }
  ],
  "selection": "No tuning, model replacement or threshold adjustment; descriptive subgroup comparisons not included in the primary hypothesis family",
  "reviewer_note": "Hash overlap can indicate repeat reviewers across restaurant-disjoint cohorts. No identifiers are exported."
}
```

