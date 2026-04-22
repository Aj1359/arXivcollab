import pandas as pd
import matplotlib.pyplot as plt

RESULTS_DIR = "results"

def final_plots():

    df = pd.read_csv(f"{RESULTS_DIR}/final_analysis.csv")

    # -------------------------
    # DENSITY
    # -------------------------
    plt.figure()
    plt.bar(df["subject"], df["density"])
    plt.title("Density Comparison Across Subjects")
    plt.xticks(rotation=45)
    plt.savefig(f"{RESULTS_DIR}/final_density.png")
    plt.close()

    # -------------------------
    # AVG DEGREE
    # -------------------------
    plt.figure()
    plt.bar(df["subject"], df["avg_degree"])
    plt.title("Average Degree Comparison")
    plt.xticks(rotation=45)
    plt.savefig(f"{RESULTS_DIR}/final_avg_degree.png")
    plt.close()

    # -------------------------
    # COMPONENTS (FRAGMENTATION)
    # -------------------------
    plt.figure()
    plt.bar(df["subject"], df["components"])
    plt.title("Fragmentation (Number of Components)")
    plt.xticks(rotation=45)
    plt.savefig(f"{RESULTS_DIR}/final_components.png")
    plt.close()

    # -------------------------
    # INTRA vs INTER EDGES
    # -------------------------
    plt.figure()
    plt.bar(df["subject"], df["intra_edges"], label="Intra")
    plt.bar(df["subject"], df["inter_edges"], bottom=df["intra_edges"], label="Inter")
    plt.legend()
    plt.title("Intra vs Inter Community Edges")
    plt.xticks(rotation=45)
    plt.savefig(f"{RESULTS_DIR}/final_intra_inter.png")
    plt.close()

    print("Final comparison plots saved")