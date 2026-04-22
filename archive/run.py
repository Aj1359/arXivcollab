import os
import pandas as pd

from src.subject_analysis import analyze_subject
from src.comparison import compare_subjects
from src.link_prediction import link_prediction
from src.powerlaw import plot_powerlaw
from src.robustness import robustness_curve
from src.utils import load_graph
from src.community_interaction import community_interaction, build_community_graph

# -------------------------
# SET PATH
# -------------------------
DATA_DIR = "data"

os.makedirs(DATA_DIR, exist_ok=True)

print("Working Dir:", os.getcwd())
print("Files in data/:", os.listdir(DATA_DIR))

# -------------------------
# SUBJECT GROUPS
# -------------------------
light_subjects = ["qbio", "qfin", "stat", "econ", "eess", "math"]
heavy_subjects = ["cs", "physics"]

all_subjects = light_subjects + heavy_subjects

# -------------------------
# 1. SUBJECT ANALYSIS
# -------------------------
print("\n===== SUBJECT ANALYSIS =====")

all_results = []

for s in all_subjects:

    print(f"\nAnalyzing: {s}")

    res = analyze_subject(s)   # must return dict
    all_results.append(res)

# -------------------------
# SAVE FINAL ANALYSIS
# -------------------------
df_final = pd.DataFrame(all_results)
df_final.to_csv(f"results/final_analysis.csv", index=False)

print("\n Saved: final_analysis.csv")

# -------------------------
# 2. COMPARISON
# -------------------------
print("\n===== COMPARISON =====")

df_comp = compare_subjects(all_subjects)
df_comp.to_csv(f"results/comparison_results.csv", index=False)

print(" Saved: comparison_results.csv")

# -------------------------
# 3. EXTRA ANALYSIS (LIGHT)
# -------------------------
print("\n===== EXTRA ANALYSIS (LIGHT SUBJECTS) =====")

for s in light_subjects:

    print("\nExtra analysis:", s)

    G = load_graph(s)

    plot_powerlaw(G, s)
    robustness_curve(G, s)

    link_prediction(s, sample_size=20000, top_k=20)

# -------------------------
# 4. EXTRA ANALYSIS (HEAVY)
# -------------------------
print("\n===== EXTRA ANALYSIS (HEAVY SUBJECTS) =====")

for s in heavy_subjects:

    print("\n FAST MODE:", s)

    G = load_graph(s)

    plot_powerlaw(G, s)
    robustness_curve(G, s)

    link_prediction(s, sample_size=5000, top_k=50)
print("\n===== COMMUNITY ANALYSIS =====")

for s in all_subjects:
    community_interaction(s)
    build_community_graph(s)
print("\n ALL TASKS COMPLETED")