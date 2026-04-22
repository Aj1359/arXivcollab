import pandas as pd
import matplotlib.pyplot as plt

def compare_subjects(subjects):

    rows = []

    for s in subjects:
        df = pd.read_csv(f"data/{s}_analysis.csv")
        df["subject"] = s
        rows.append(df)

    df_all = pd.concat(rows)

    df_all.to_csv("results/subject_comparison.csv", index=False)

    print("\n MOST COLLABORATIVE:",
          df_all.sort_values("density", ascending=False).iloc[0]["subject"])

    print(" MOST FRAGMENTED:",
          df_all.sort_values("num_components", ascending=False).iloc[0]["subject"])

    # PLOTS
    plt.figure()
    plt.bar(df_all["subject"], df_all["density"])
    plt.title("Density Comparison")
    plt.savefig("results/density_comparison.png")
    plt.close()

    plt.figure()
    plt.bar(df_all["subject"], df_all["clustering"])
    plt.title("Clustering Comparison")
    plt.savefig("results/clustering_comparison.png")
    plt.close()

    return df_all