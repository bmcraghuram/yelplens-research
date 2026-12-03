# Independent Verification Report

Owner-only local empirical report. Unpublished, AI-assisted, not peer reviewed. Sharing permission has not been established.

{
  "status": "passed",
  "metric_checks": [
    {
      "phase1_preserved_files": 100
    },
    {
      "confirmation_model": "linear_1000_123",
      "n": 3999,
      "discrepancies": {
        "macro_f1": 1.1102230246251565e-16,
        "accuracy": 0.0,
        "nll": 0.0,
        "brier": 2.7755575615628914e-17
      }
    },
    {
      "confirmation_model": "svm_1000_123",
      "n": 3999,
      "discrepancies": {
        "macro_f1": 0.0,
        "accuracy": 0.0,
        "nll": 0.0,
        "brier": 2.7755575615628914e-17
      }
    },
    {
      "confirmation_model": "mlp_1000_123",
      "n": 3999,
      "discrepancies": {
        "macro_f1": 0.0,
        "accuracy": 0.0,
        "nll": 0.0,
        "brier": 0.0
      }
    },
    {
      "confirmation_model": "frozen_torch_1000_123",
      "n": 3999,
      "discrepancies": {
        "macro_f1": 0.0,
        "accuracy": 0.0,
        "nll": 0.0,
        "brier": 0.0
      }
    },
    {
      "confirmation_model": "partial_1000_123",
      "n": 3999,
      "discrepancies": {
        "macro_f1": 0.0,
        "accuracy": 0.0,
        "nll": 0.0,
        "brier": 0.0
      }
    },
    {
      "policy": "composite_budget1",
      "n": 3003,
      "discrepancies": {
        "macro_f1": 0.0,
        "accuracy": 0.0,
        "nll": 0.0,
        "brier": 2.7755575615628914e-17
      }
    },
    {
      "policy": "composite_budget2",
      "n": 3003,
      "discrepancies": {
        "macro_f1": 0.0,
        "accuracy": 0.0,
        "nll": 0.0,
        "brier": 2.7755575615628914e-17
      }
    },
    {
      "policy": "frozen_budget0",
      "n": 3003,
      "discrepancies": {
        "macro_f1": 0.0,
        "accuracy": 0.0,
        "nll": 0.0,
        "brier": 5.551115123125783e-17
      }
    },
    {
      "policy": "periodic_budget1",
      "n": 3003,
      "discrepancies": {
        "macro_f1": 1.1102230246251565e-16,
        "accuracy": 0.0,
        "nll": 0.0,
        "brier": 0.0
      }
    },
    {
      "policy": "periodic_budget2",
      "n": 3003,
      "discrepancies": {
        "macro_f1": 0.0,
        "accuracy": 0.0,
        "nll": 0.0,
        "brier": 0.0
      }
    },
    {
      "policy": "rolling_budget1",
      "n": 3003,
      "discrepancies": {
        "macro_f1": 0.0,
        "accuracy": 0.0,
        "nll": 0.0,
        "brier": 0.0
      }
    },
    {
      "policy": "rolling_budget2",
      "n": 3003,
      "discrepancies": {
        "macro_f1": 0.0,
        "accuracy": 0.0,
        "nll": 0.0,
        "brier": 0.0
      }
    },
    {
      "policy": "semantic_budget1",
      "n": 3003,
      "discrepancies": {
        "macro_f1": 0.0,
        "accuracy": 0.0,
        "nll": 0.0,
        "brier": 5.551115123125783e-17
      }
    },
    {
      "policy": "semantic_budget2",
      "n": 3003,
      "discrepancies": {
        "macro_f1": 0.0,
        "accuracy": 0.0,
        "nll": 0.0,
        "brier": 5.551115123125783e-17
      }
    },
    {
      "policy": "uncertainty_recalibrate_budget1",
      "n": 3003,
      "discrepancies": {
        "macro_f1": 0.0,
        "accuracy": 0.0,
        "nll": 0.0,
        "brier": 5.551115123125783e-17
      }
    },
    {
      "policy": "uncertainty_recalibrate_budget2",
      "n": 3003,
      "discrepancies": {
        "macro_f1": 0.0,
        "accuracy": 0.0,
        "nll": 0.0,
        "brier": 5.551115123125783e-17
      }
    },
    {
      "matched_periodic": true,
      "n": 3003,
      "discrepancies": {
        "macro_f1": 1.1102230246251565e-16,
        "accuracy": 0.0,
        "nll": 0.0,
        "brier": 0.0
      }
    }
  ],
  "business_forecast_rows": 254,
  "business_observed_rows": 248,
  "independent_business_intervals": [
    {
      "model": "history",
      "baseline": "historical_average",
      "difference": -0.0009621543095801503,
      "ci95": [
        -0.007720913276949871,
        0.005676956043781603
      ]
    },
    {
      "model": "topics",
      "baseline": "historical_average",
      "difference": 0.0009035179837954993,
      "ci95": [
        -0.00772280312736003,
        0.009968018053718492
      ]
    },
    {
      "model": "topics",
      "baseline": "history",
      "difference": 0.0018656722933756494,
      "ci95": [
        -0.002948062805116932,
        0.0065278597385279484
      ]
    },
    {
      "model": "contextual_sentiment",
      "baseline": "historical_average",
      "difference": -0.00010596999139892274,
      "ci95": [
        -0.008167849904143766,
        0.00744476719759916
      ]
    },
    {
      "model": "contextual_sentiment",
      "baseline": "history",
      "difference": 0.0008561843181812274,
      "ci95": [
        -0.00193910548876767,
        0.0035972159913088696
      ]
    },
    {
      "model": "nlp_uncertainty",
      "baseline": "historical_average",
      "difference": 0.0030178922549457306,
      "ci95": [
        -0.00586303950384958,
        0.011708705865242119
      ]
    },
    {
      "model": "nlp_uncertainty",
      "baseline": "history",
      "difference": 0.003980046564525881,
      "ci95": [
        -0.0007603836046536319,
        0.009077988944261097
      ]
    },
    {
      "model": "nlp_drift",
      "baseline": "historical_average",
      "difference": 0.0037016107372327255,
      "ci95": [
        -0.005118977709824492,
        0.012792796275132324
      ]
    },
    {
      "model": "nlp_drift",
      "baseline": "history",
      "difference": 0.004663765046812877,
      "ci95": [
        -7.501699489894529e-05,
        0.009791950718513113
      ]
    }
  ],
  "independent_confirmation_difference_ci95": [
    0.03122772332969511,
    0.07215565972480675
  ],
  "phase1_files_unchanged": 100,
  "implementation": "Plain Python confusion counting/logarithms; independently grouped cluster error sums and row-derived confusion matrices. No production metric helpers used.",
  "limitations": "Does not establish semantic validity of topic labels or correctness of absent human annotations."
}

Verification checks saved predictions and source labels, source-derived quarter outcomes, origin-only eligibility, training outcome dates, label delays, selection hashes and unchanged Phase1 hashes. It does not establish scientific validity merely through successful arithmetic.
