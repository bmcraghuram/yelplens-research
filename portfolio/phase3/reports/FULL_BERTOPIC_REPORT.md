# Full BERTopic and simpler-method comparison

Owner-only local research evidence. Sharing requires applicable permission.

```json
{
  "status": "actual BERTopic package executed",
  "encoder": "e5",
  "training_reviews": 3000,
  "development_reviews": 450,
  "results": [
    {
      "method": "bertopic",
      "seed": 21,
      "parameters": {
        "neighbors": 10,
        "min_cluster": 20
      },
      "topics": 24,
      "coherence_umass_development": -1.4809968043508484,
      "diversity": 0.5958333333333333,
      "training_coverage": 0.705,
      "development_coverage": 0.5222222222222223,
      "training_outlier_rate": 0.295,
      "development_outlier_rate": 0.4777777777777778,
      "word_redundancy": 0.5489276349179497,
      "seconds": 40.51834529999178
    },
    {
      "method": "bertopic",
      "seed": 42,
      "parameters": {
        "neighbors": 10,
        "min_cluster": 20
      },
      "topics": 27,
      "coherence_umass_development": -1.7311705765672194,
      "diversity": 0.6037037037037037,
      "training_coverage": 0.616,
      "development_coverage": 0.42,
      "training_outlier_rate": 0.384,
      "development_outlier_rate": 0.58,
      "word_redundancy": 0.5494235352548276,
      "seconds": 15.329336900031194
    },
    {
      "method": "bertopic",
      "seed": 123,
      "parameters": {
        "neighbors": 10,
        "min_cluster": 20
      },
      "topics": 27,
      "coherence_umass_development": -1.5377865070522887,
      "diversity": 0.6,
      "training_coverage": 0.6873333333333334,
      "development_coverage": 0.4911111111111111,
      "training_outlier_rate": 0.31266666666666665,
      "development_outlier_rate": 0.5088888888888888,
      "word_redundancy": 0.554846589334245,
      "seconds": 15.40468169999076
    },
    {
      "method": "bertopic",
      "seed": 21,
      "parameters": {
        "neighbors": 10,
        "min_cluster": 50
      },
      "topics": 11,
      "coherence_umass_development": -1.6373248473308617,
      "diversity": 0.5727272727272728,
      "training_coverage": 0.6833333333333333,
      "development_coverage": 0.5377777777777778,
      "training_outlier_rate": 0.31666666666666665,
      "development_outlier_rate": 0.4622222222222222,
      "word_redundancy": 0.6347006357806042,
      "seconds": 21.408963900001254
    },
    {
      "method": "bertopic",
      "seed": 42,
      "parameters": {
        "neighbors": 10,
        "min_cluster": 50
      },
      "topics": 10,
      "coherence_umass_development": -1.6755376578772876,
      "diversity": 0.62,
      "training_coverage": 0.7003333333333334,
      "development_coverage": 0.52,
      "training_outlier_rate": 0.2996666666666667,
      "development_outlier_rate": 0.48,
      "word_redundancy": 0.6224716690605157,
      "seconds": 21.737899700005073
    },
    {
      "method": "bertopic",
      "seed": 123,
      "parameters": {
        "neighbors": 10,
        "min_cluster": 50
      },
      "topics": 8,
      "coherence_umass_development": -1.831649025676737,
      "diversity": 0.6125,
      "training_coverage": 0.8083333333333333,
      "development_coverage": 0.6488888888888888,
      "training_outlier_rate": 0.19166666666666668,
      "development_outlier_rate": 0.3511111111111111,
      "word_redundancy": 0.6724202043465817,
      "seconds": 20.347064099973068
    },
    {
      "method": "bertopic",
      "seed": 21,
      "parameters": {
        "neighbors": 30,
        "min_cluster": 20
      },
      "topics": 20,
      "coherence_umass_development": -1.7060425213761974,
      "diversity": 0.58,
      "training_coverage": 0.653,
      "development_coverage": 0.2733333333333333,
      "training_outlier_rate": 0.347,
      "development_outlier_rate": 0.7266666666666667,
      "word_redundancy": 0.5652771067528963,
      "seconds": 24.102034299983643
    },
    {
      "method": "bertopic",
      "seed": 42,
      "parameters": {
        "neighbors": 30,
        "min_cluster": 20
      },
      "topics": 18,
      "coherence_umass_development": -1.663559362117652,
      "diversity": 0.5833333333333334,
      "training_coverage": 0.6993333333333334,
      "development_coverage": 0.3333333333333333,
      "training_outlier_rate": 0.3006666666666667,
      "development_outlier_rate": 0.6666666666666666,
      "word_redundancy": 0.5838316540981086,
      "seconds": 31.820672500005458
    },
    {
      "method": "bertopic",
      "seed": 123,
      "parameters": {
        "neighbors": 30,
        "min_cluster": 20
      },
      "topics": 23,
      "coherence_umass_development": -1.6994782207952432,
      "diversity": 0.5434782608695652,
      "training_coverage": 0.6313333333333333,
      "development_coverage": 0.28888888888888886,
      "training_outlier_rate": 0.36866666666666664,
      "development_outlier_rate": 0.7111111111111111,
      "word_redundancy": 0.5610046712333626,
      "seconds": 18.957137699995656
    },
    {
      "method": "bertopic",
      "seed": 21,
      "parameters": {
        "neighbors": 30,
        "min_cluster": 50
      },
      "topics": 9,
      "coherence_umass_development": -1.7525747438934944,
      "diversity": 0.5777777777777777,
      "training_coverage": 0.772,
      "development_coverage": 0.45111111111111113,
      "training_outlier_rate": 0.228,
      "development_outlier_rate": 0.5488888888888889,
      "word_redundancy": 0.6474491996256622,
      "seconds": 17.45555020001484
    },
    {
      "method": "bertopic",
      "seed": 42,
      "parameters": {
        "neighbors": 30,
        "min_cluster": 50
      },
      "topics": 9,
      "coherence_umass_development": -1.7384640642548905,
      "diversity": 0.6111111111111112,
      "training_coverage": 0.751,
      "development_coverage": 0.38666666666666666,
      "training_outlier_rate": 0.249,
      "development_outlier_rate": 0.6133333333333333,
      "word_redundancy": 0.6479537302647593,
      "seconds": 16.943245999980718
    },
    {
      "method": "bertopic",
      "seed": 123,
      "parameters": {
        "neighbors": 30,
        "min_cluster": 50
      },
      "topics": 7,
      "coherence_umass_development": -1.7522516006113056,
      "diversity": 0.6428571428571429,
      "training_coverage": 0.7163333333333334,
      "development_coverage": 0.4577777777777778,
      "training_outlier_rate": 0.2836666666666667,
      "development_outlier_rate": 0.5422222222222223,
      "word_redundancy": 0.6330950968938399,
      "seconds": 15.498915800009854
    },
    {
      "method": "lda",
      "seed": 21,
      "topics": 8,
      "coherence_umass_development": -1.411064018163518,
      "diversity": 0.7625,
      "training_coverage": 1.0,
      "development_coverage": 1.0,
      "training_outlier_rate": 0.0,
      "development_outlier_rate": 0.0,
      "word_redundancy": 0.4265635379903934,
      "seconds": 4.51569999998901,
      "mean_seed_stability": 0.7020616759870633
    },
    {
      "method": "lda",
      "seed": 42,
      "topics": 8,
      "coherence_umass_development": -1.1095471902421883,
      "diversity": 0.8375,
      "training_coverage": 1.0,
      "development_coverage": 1.0,
      "training_outlier_rate": 0.0,
      "development_outlier_rate": 0.0,
      "word_redundancy": 0.40273171278352016,
      "seconds": 7.493796800030395,
      "mean_seed_stability": 0.7020616759870633
    },
    {
      "method": "lda",
      "seed": 123,
      "topics": 8,
      "coherence_umass_development": -1.510897361902652,
      "diversity": 0.8,
      "training_coverage": 1.0,
      "development_coverage": 1.0,
      "training_outlier_rate": 0.0,
      "development_outlier_rate": 0.0,
      "word_redundancy": 0.44729722932515176,
      "seconds": 8.572719199990388,
      "mean_seed_stability": 0.7020616759870633
    },
    {
      "method": "nmf",
      "seed": 21,
      "topics": 8,
      "coherence_umass_development": -1.7125704893574316,
      "diversity": 0.7875,
      "training_coverage": 1.0,
      "development_coverage": 1.0,
      "training_outlier_rate": 0.0,
      "development_outlier_rate": 0.0,
      "word_redundancy": 0.21456624636905597,
      "seconds": 0.8800337999709882,
      "mean_seed_stability": 0.999999500510705
    },
    {
      "method": "nmf",
      "seed": 42,
      "topics": 8,
      "coherence_umass_development": -1.7125704893574316,
      "diversity": 0.7875,
      "training_coverage": 1.0,
      "development_coverage": 1.0,
      "training_outlier_rate": 0.0,
      "development_outlier_rate": 0.0,
      "word_redundancy": 0.21456319191677686,
      "seconds": 0.7249665999552235,
      "mean_seed_stability": 0.999999500510705
    },
    {
      "method": "nmf",
      "seed": 123,
      "topics": 8,
      "coherence_umass_development": -1.7125704893574316,
      "diversity": 0.7875,
      "training_coverage": 1.0,
      "development_coverage": 1.0,
      "training_outlier_rate": 0.0,
      "development_outlier_rate": 0.0,
      "word_redundancy": 0.21456545731798043,
      "seconds": 0.7859186999849044,
      "mean_seed_stability": 0.999999500510705
    },
    {
      "method": "kmeans_ctfidf",
      "seed": 21,
      "topics": 8,
      "coherence_umass_development": -1.4417243953778378,
      "diversity": 0.375,
      "training_coverage": 1.0,
      "development_coverage": 1.0,
      "training_outlier_rate": 0.0,
      "development_outlier_rate": 0.0,
      "word_redundancy": 0.8153068781972166,
      "seconds": 0.4613653999986127,
      "mean_seed_stability": 0.943282857156176
    },
    {
      "method": "kmeans_ctfidf",
      "seed": 42,
      "topics": 8,
      "coherence_umass_development": -1.403108814568296,
      "diversity": 0.4,
      "training_coverage": 1.0,
      "development_coverage": 1.0,
      "training_outlier_rate": 0.0,
      "development_outlier_rate": 0.0,
      "word_redundancy": 0.7928120651638862,
      "seconds": 0.23064139997586608,
      "mean_seed_stability": 0.943282857156176
    },
    {
      "method": "kmeans_ctfidf",
      "seed": 123,
      "topics": 8,
      "coherence_umass_development": -1.532194624742419,
      "diversity": 0.45,
      "training_coverage": 1.0,
      "development_coverage": 1.0,
      "training_outlier_rate": 0.0,
      "development_outlier_rate": 0.0,
      "word_redundancy": 0.8313275410894673,
      "seconds": 0.22647940000751987,
      "mean_seed_stability": 0.943282857156176
    },
    {
      "method": "pca_sklearn_hdbscan",
      "seed": 21,
      "topics": 2,
      "coherence_umass_development": -1.397326190574526,
      "diversity": 0.75,
      "training_coverage": 0.10866666666666666,
      "development_coverage": null,
      "training_outlier_rate": 0.8913333333333333,
      "development_outlier_rate": null,
      "word_redundancy": 0.6641460659616296,
      "seconds": 0.4156356999883428,
      "mean_seed_stability": 0.9984141032027717
    },
    {
      "method": "pca_sklearn_hdbscan",
      "seed": 42,
      "topics": 2,
      "coherence_umass_development": -1.5047596989298628,
      "diversity": 0.8,
      "training_coverage": 0.10433333333333333,
      "development_coverage": null,
      "training_outlier_rate": 0.8956666666666667,
      "development_outlier_rate": null,
      "word_redundancy": 0.6598347797230327,
      "seconds": 0.4052536999806762,
      "mean_seed_stability": 0.9984141032027717
    },
    {
      "method": "pca_sklearn_hdbscan",
      "seed": 123,
      "topics": 2,
      "coherence_umass_development": -1.4874447405823472,
      "diversity": 0.8,
      "training_coverage": 0.11,
      "development_coverage": null,
      "training_outlier_rate": 0.89,
      "development_outlier_rate": null,
      "word_redundancy": 0.6656637029464021,
      "seconds": 0.392917999997735,
      "mean_seed_stability": 0.9984141032027717
    }
  ],
  "bertopic_selected_parameters": {
    "neighbors": 10,
    "min_cluster": 50
  },
  "selected_seed_stability": 0.7891225723743694,
  "bootstrap": [
    {
      "method": "bertopic",
      "replicate": 0,
      "reviews": 2761,
      "restaurants": 189,
      "stability": 0.7049713418831327,
      "coverage": 0.7356030423759508
    },
    {
      "method": "bertopic",
      "replicate": 1,
      "reviews": 3037,
      "restaurants": 199,
      "stability": 0.6576325308830206,
      "coverage": 0.7049720118538031
    },
    {
      "method": "bertopic",
      "replicate": 2,
      "reviews": 3118,
      "restaurants": 190,
      "stability": 0.5630854627936258,
      "coverage": 0.6760744066709429
    },
    {
      "method": "bertopic",
      "replicate": 3,
      "reviews": 2733,
      "restaurants": 210,
      "stability": 0.17333641568896102,
      "coverage": 0.9806073911452616
    },
    {
      "method": "bertopic",
      "replicate": 4,
      "reviews": 3123,
      "restaurants": 195,
      "stability": 0.7873326277889953,
      "coverage": 0.7223823246878002
    },
    {
      "method": "lda",
      "replicate": 0,
      "reviews": 2986,
      "restaurants": 204,
      "stability": 0.7604924817846468,
      "coverage": 1.0
    },
    {
      "method": "lda",
      "replicate": 1,
      "reviews": 2657,
      "restaurants": 201,
      "stability": 0.7786717743161089,
      "coverage": 1.0
    },
    {
      "method": "lda",
      "replicate": 2,
      "reviews": 2913,
      "restaurants": 200,
      "stability": 0.7220548348384657,
      "coverage": 1.0
    },
    {
      "method": "lda",
      "replicate": 3,
      "reviews": 2951,
      "restaurants": 202,
      "stability": 0.7271369259522525,
      "coverage": 1.0
    },
    {
      "method": "lda",
      "replicate": 4,
      "reviews": 3050,
      "restaurants": 201,
      "stability": 0.7169789793902316,
      "coverage": 1.0
    },
    {
      "method": "nmf",
      "replicate": 0,
      "reviews": 2801,
      "restaurants": 195,
      "stability": 0.9052565618149427,
      "coverage": 1.0
    },
    {
      "method": "nmf",
      "replicate": 1,
      "reviews": 2799,
      "restaurants": 199,
      "stability": 0.9165948483172967,
      "coverage": 1.0
    },
    {
      "method": "nmf",
      "replicate": 2,
      "reviews": 2957,
      "restaurants": 198,
      "stability": 0.9118489677909619,
      "coverage": 1.0
    },
    {
      "method": "nmf",
      "replicate": 3,
      "reviews": 3641,
      "restaurants": 192,
      "stability": 0.8790810902203869,
      "coverage": 1.0
    },
    {
      "method": "nmf",
      "replicate": 4,
      "reviews": 3309,
      "restaurants": 198,
      "stability": 0.8596794258449749,
      "coverage": 1.0
    },
    {
      "method": "kmeans_ctfidf",
      "replicate": 0,
      "reviews": 3375,
      "restaurants": 196,
      "stability": 0.8772669096765267,
      "coverage": 1.0
    },
    {
      "method": "kmeans_ctfidf",
      "replicate": 1,
      "reviews": 2948,
      "restaurants": 205,
      "stability": 0.9093124615442398,
      "coverage": 1.0
    },
    {
      "method": "kmeans_ctfidf",
      "replicate": 2,
      "reviews": 2846,
      "restaurants": 203,
      "stability": 0.9258365458219814,
      "coverage": 1.0
    },
    {
      "method": "kmeans_ctfidf",
      "replicate": 3,
      "reviews": 2688,
      "restaurants": 189,
      "stability": 0.8819840210433271,
      "coverage": 1.0
    },
    {
      "method": "kmeans_ctfidf",
      "replicate": 4,
      "reviews": 3083,
      "restaurants": 201,
      "stability": 0.9238449201693277,
      "coverage": 1.0
    },
    {
      "method": "pca_sklearn_hdbscan",
      "replicate": 0,
      "reviews": 2948,
      "restaurants": 203,
      "stability": 0.8523393698824775,
      "coverage": 0.3493894165535957
    },
    {
      "method": "pca_sklearn_hdbscan",
      "replicate": 1,
      "reviews": 2774,
      "restaurants": 199,
      "stability": 0.83170017569032,
      "coverage": 0.28586878154289835
    },
    {
      "method": "pca_sklearn_hdbscan",
      "replicate": 2,
      "reviews": 2620,
      "restaurants": 200,
      "stability": 0.9422918286227544,
      "coverage": 0.2583969465648855
    },
    {
      "method": "pca_sklearn_hdbscan",
      "replicate": 3,
      "reviews": 3301,
      "restaurants": 202,
      "stability": 0.642467928586411,
      "coverage": 0.21690396849439564
    },
    {
      "method": "pca_sklearn_hdbscan",
      "replicate": 4,
      "reviews": 2748,
      "restaurants": 208,
      "stability": 0.6384655720934487,
      "coverage": 0.26055312954876275
    }
  ],
  "top_words": {
    "bertopic": [
      [
        "food",
        "service",
        "like",
        "just",
        "time",
        "ordered",
        "place",
        "order",
        "good",
        "minutes"
      ],
      [
        "tucson",
        "food",
        "best",
        "place",
        "great",
        "good",
        "ive",
        "favorite",
        "restaurant",
        "sushi"
      ],
      [
        "great",
        "food",
        "service",
        "good",
        "staff",
        "excellent",
        "friendly",
        "place",
        "definitely",
        "delicious"
      ],
      [
        "breakfast",
        "eggs",
        "benedict",
        "pancake",
        "place",
        "great",
        "food",
        "snickerdoodle",
        "good",
        "service"
      ],
      [
        "ramen",
        "sushi",
        "good",
        "place",
        "roll",
        "great",
        "noodles",
        "bowl",
        "broth",
        "spicy"
      ],
      [
        "mexican",
        "tacos",
        "food",
        "salsa",
        "great",
        "good",
        "place",
        "burrito",
        "chips",
        "tamales"
      ],
      [
        "pho",
        "chinese",
        "food",
        "thai",
        "good",
        "spring",
        "place",
        "rice",
        "noodles",
        "service"
      ],
      [
        "good",
        "service",
        "food",
        "place",
        "little",
        "drinks",
        "bar",
        "like",
        "didnt",
        "just"
      ],
      [
        "pizza",
        "good",
        "great",
        "beer",
        "salad",
        "pizzas",
        "place",
        "amazing",
        "crust",
        "like"
      ],
      [
        "burger",
        "burgers",
        "fries",
        "shake",
        "service",
        "good",
        "zinburger",
        "great",
        "got",
        "just"
      ],
      [
        "tacos",
        "good",
        "place",
        "salsa",
        "came",
        "ordered",
        "food",
        "great",
        "really",
        "fresh"
      ]
    ],
    "lda": [
      [
        "wheat",
        "la",
        "sun",
        "oysters",
        "fajitas",
        "muy",
        "el",
        "ed",
        "blow",
        "dorado"
      ],
      [
        "food",
        "good",
        "place",
        "great",
        "service",
        "delicious",
        "tucson",
        "menu",
        "time",
        "just"
      ],
      [
        "like",
        "good",
        "just",
        "really",
        "place",
        "cheese",
        "ordered",
        "sandwich",
        "got",
        "don"
      ],
      [
        "original",
        "student",
        "dj",
        "college",
        "maki",
        "bang",
        "hidden",
        "buck",
        "bowling",
        "activities"
      ],
      [
        "burger",
        "fries",
        "burgers",
        "onion",
        "rings",
        "zinburger",
        "shake",
        "medium",
        "bun",
        "dont"
      ],
      [
        "pizza",
        "place",
        "food",
        "good",
        "ve",
        "like",
        "restaurant",
        "tucson",
        "service",
        "years"
      ],
      [
        "food",
        "service",
        "time",
        "minutes",
        "came",
        "order",
        "just",
        "got",
        "table",
        "took"
      ],
      [
        "time",
        "order",
        "service",
        "customer",
        "business",
        "don",
        "work",
        "food",
        "employees",
        "10"
      ]
    ],
    "nmf": [
      [
        "time",
        "order",
        "minutes",
        "food",
        "came",
        "service",
        "table",
        "took",
        "just",
        "asked"
      ],
      [
        "great",
        "place",
        "food",
        "love",
        "service",
        "atmosphere",
        "staff",
        "friendly",
        "nice",
        "drinks"
      ],
      [
        "pizza",
        "salad",
        "crust",
        "slice",
        "cheese",
        "beer",
        "pizzas",
        "like",
        "ordered",
        "sauce"
      ],
      [
        "chicken",
        "ordered",
        "cheese",
        "burger",
        "salad",
        "sauce",
        "fries",
        "just",
        "flavor",
        "like"
      ],
      [
        "sushi",
        "ramen",
        "roll",
        "rolls",
        "place",
        "spicy",
        "bowl",
        "broth",
        "japanese",
        "obon"
      ],
      [
        "good",
        "food",
        "really",
        "service",
        "prices",
        "place",
        "friendly",
        "excellent",
        "pretty",
        "nice"
      ],
      [
        "best",
        "tucson",
        "amazing",
        "ve",
        "food",
        "recommend",
        "town",
        "favorite",
        "mexican",
        "delicious"
      ],
      [
        "breakfast",
        "coffee",
        "eggs",
        "toast",
        "pancake",
        "benedict",
        "burritos",
        "love",
        "prices",
        "bacon"
      ]
    ],
    "kmeans_ctfidf": [
      [
        "good",
        "food",
        "service",
        "place",
        "like",
        "really",
        "just",
        "little",
        "great",
        "time"
      ],
      [
        "good",
        "place",
        "food",
        "like",
        "really",
        "great",
        "just",
        "little",
        "time",
        "service"
      ],
      [
        "food",
        "service",
        "like",
        "time",
        "just",
        "ordered",
        "place",
        "order",
        "good",
        "don"
      ],
      [
        "great",
        "food",
        "service",
        "place",
        "good",
        "friendly",
        "staff",
        "delicious",
        "love",
        "amazing"
      ],
      [
        "tacos",
        "mexican",
        "food",
        "salsa",
        "great",
        "place",
        "good",
        "ve",
        "best",
        "burrito"
      ],
      [
        "great",
        "good",
        "place",
        "food",
        "service",
        "delicious",
        "time",
        "just",
        "chicken",
        "menu"
      ],
      [
        "tucson",
        "good",
        "food",
        "place",
        "just",
        "like",
        "ve",
        "ramen",
        "restaurant",
        "menu"
      ],
      [
        "tucson",
        "best",
        "food",
        "place",
        "great",
        "amazing",
        "good",
        "favorite",
        "delicious",
        "ve"
      ]
    ],
    "pca_sklearn_hdbscan": [
      [
        "great",
        "food",
        "place",
        "good",
        "service",
        "delicious",
        "time",
        "amazing",
        "just",
        "menu"
      ],
      [
        "food",
        "just",
        "service",
        "like",
        "ordered",
        "don",
        "said",
        "got",
        "place",
        "good"
      ]
    ]
  },
  "prior_density_result": {
    "name": "PCA plus sklearn HDBSCAN; NOT full BERTopic",
    "development_training_reviews": 3000,
    "clusters": 2,
    "outlier_proportion": 0.717,
    "assignment_coverage": 0.283
  },
  "comparability": "All new methods fit the same3000 training reviews and shared train-only vocabulary. The historical outlier observation used a different bounded cohort and a different MiniLM sequence length; it remains historical, not an identical-data treatment contrast. PCA sklearn HDBSCAN lacks supported held-out assignment and is marked unavailable there.",
  "interpretation": "Coherence/diversity/stability are proxies, not expert interpretability. Bootstrap fits resample restaurant blocks; five refits are a bounded sensitivity, not precise coverage intervals."
}
```

