"""Notebook-faithful labels, metrics and recommendations."""

APP_TITLE = "26RP01151 MUGISHA — UNSUPERVISED MACHINE LEARNING"
APP_NAME = "26RP01151-MUGISHA-UNSUPERVISED"
AUTHOR_NAME = "Jean de Dieu Mugisha"
STUDENT_ID = "26RP01151"
GITHUB_REPO = "https://github.com/TuyFred/26RP01151-MUGISHA"

ISOKO_FEATURES = [
    "Age",
    "MonthlyIncome_RWF",
    "VisitsPerMonth",
    "AvgBasket_RWF",
    "MoMoPayment_Percent",
    "Distance_km",
    "Membership_Months",
]

ISOKO_CLUSTER_NAMES = {
    0: "High-Value Big-Basket Shoppers",
    1: "Middle-Income Occasional Shoppers",
    2: "Loyal Nearby Frequent Shoppers",
    3: "Young Mobile Money Shoppers",
}

ISOKO_CLUSTER_TRAITS = {
    0: "Highest income (about 929,000 RWF) and by far the largest basket (about 52,500 RWF). They visit about 5 times a month, live furthest from the shop, and have been members for about 3 years.",
    1: "Middle income and a medium basket. They visit about 6 times a month, live a moderate distance away, and have been members for about 2.5 years.",
    2: "Oldest group. They visit about 16 times a month but spend the smallest baskets, live closest to the shop, have the longest membership, and use Mobile Money the least.",
    3: "Youngest group. Low income, small basket, few visits, newest members, and the highest Mobile Money use.",
}

ISOKO_CLUSTER_ACTIONS = {
    0: "Offer bulk-buy and bundle discounts, reward large baskets, and add home delivery or Mobile Money cashback for high-value shoppers who live further away.",
    1: "Use mid-size promotions and loyalty points to raise visit frequency without relying only on deep discounts.",
    2: "Give member prices on daily essentials and 'buy more, save more' offers to raise the basket. Do not rely on Mobile Money-only campaigns.",
    3: "Run Mobile Money promotions, first-membership offers, and low-cost multi-buy deals on everyday items to bring young shoppers back more often.",
}

ISOKO_REPORT = {
    "original_rows": 305,
    "original_columns": 10,
    "unique_customers": 300,
    "duplicates_removed": 5,
    "n_clusters": 4,
    "silhouette": 0.540,
    "hierarchical_ari": 1.000,
    "pca_pc1": 45.60,
    "pca_pc2": 42.34,
    "pca_two_components": 87.94,
    "kmeans_random_state": 42,
    "kmeans_n_init": 10,
}

HEALTH_FEATURES = [
    "Outpatient_Visits",
    "Maternal_Visits",
    "Immunization_Visits",
    "Malaria_Cases",
    "Respiratory_Cases",
    "Medicine_Stockout_Days",
]

HEALTH_CLUSTER_NAMES = {
    0: "Lower Workload, Higher Malaria and Stockout Pressure",
    1: "High Service Workload, Lower Stockout Pressure",
}

HEALTH_CLUSTER_TRAITS = {
    0: "Lower outpatient, maternal and immunisation visits, higher malaria cases, and more medicine stockout days (about 5.1 days).",
    1: "Much higher outpatient, maternal, immunisation and respiratory workload, fewer malaria cases, and fewer stockout days (about 2.6 days).",
}

HEALTH_CLUSTER_ACTIONS = {
    0: "Investigate procurement and distribution delays, strengthen malaria surveillance and testing supplies, and keep closer stock monitoring.",
    1: "Review staffing, patient flow and essential medicine quantities so high-workload facilities can keep services moving.",
}

HEALTH_REPORT = {
    "original_rows": 600,
    "original_columns": 8,
    "facilities": 50,
    "months": 12,
    "n_clusters": 2,
    "silhouette": 0.421,
    "hierarchical_ari": 0.592,
    "pca_pc1": 65.32,
    "pca_pc2": 17.09,
    "pca_two_components": 82.41,
    "kmeans_random_state": 42,
    "kmeans_n_init": 10,
}

GENDER_OPTIONS = ["Female", "Male"]
DISTRICT_OPTIONS = ["Gasabo", "Kicukiro", "Nyarugenge"]
MONTH_OPTIONS = list(range(1, 13))

ISOKO_COLORS = {
    0: "#1D4E89",
    1: "#3B82F6",
    2: "#0F766E",
    3: "#C2410C",
}

HEALTH_COLORS = {
    0: "#B45309",
    1: "#0F766E",
}

ISOKO_DISCLOSURE = (
    "Isoko supermarket customer file used in Question 1. "
    "Clusters are shopping segments for planning, not a judgement of any customer."
)
HEALTH_DISCLOSURE = (
    "Simulated, anonymised teaching dataset of 50 fictional health facilities over 12 months. "
    "It is not official Rwanda Ministry of Health data and it does not describe real patients."
)
