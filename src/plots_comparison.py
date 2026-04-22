# src/plots_comparison.py

import pandas as pd
import matplotlib.pyplot as plt

def plot_comparison():

    df = pd.read_csv("data/subject_comparison.csv")

    # Density comparison
    plt.figure()
    plt.bar(df["subject"], df["density"])
    plt.title("Density Comparison")
    plt.savefig("data/density_comparison.png")
    plt.close()

    # Avg degree
    plt.figure()
    plt.bar(df["subject"], df["avg_degree"])
    plt.title("Average Degree")
    plt.savefig("data/degree_comparison.png")
    plt.close()

    # Components
    plt.figure()
    plt.bar(df["subject"], df["num_components"])
    plt.title("Fragmentation")
    plt.savefig("data/components.png")
    plt.close()