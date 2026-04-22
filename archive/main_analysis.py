from src.subject_analysis import analyze_subject
from plots_comparison import compare_subjects
from src.link_prediction import link_prediction
from community_analysis import community_evolution

subjects = ["physics", "cs", "math", "qbio", "qfin", "stat", "eess", "econ"]

# -------------------------
# SUBJECT ANALYSIS
# -------------------------
for s in subjects:
    print("\nANALYZING:", s)
    analyze_subject(s)

# -------------------------
# COMPARISON
# -------------------------
compare_subjects(subjects)

# -------------------------
# LINK PREDICTION
# -------------------------
for s in subjects:
    print("\n LINK PREDICTION:", s)
    link_prediction(s)

# -------------------------
# COMMUNITY EVOLUTION
# -------------------------
for s in subjects:
    community_evolution(s)