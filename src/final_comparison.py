import pandas as pd
import matplotlib.pyplot as plt
from src.final_subject_report import subject_report

def full_analysis(subjects):

    results = []

    for s in subjects:
        res = subject_report(s)
        results.append(res)

    df = pd.DataFrame(results)
    df.to_csv("data/final_analysis.csv", index=False)

    print("\n===== SUMMARY =====")
    print(df)

    # -------------------------
    # PLOTS
    # -------------------------

    # Density
    plt.figure()
    plt.bar(df["subject"], df["density"])
    plt.title("Density Comparison")
    plt.savefig("data/final_density.png")
    plt.close()

    # Components
    plt.figure()
    plt.bar(df["subject"], df["components"])
    plt.title("Fragmentation")
    plt.savefig("data/final_components.png")
    plt.close()

    # Communities
    plt.figure()
    plt.bar(df["subject"], df["communities"])
    plt.title("Communities Count")
    plt.savefig("data/final_communities.png")
    plt.close()

    return df