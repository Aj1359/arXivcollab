import pandas as pd
import networkx as nx
from collections import defaultdict
from src.utils import load_graph

RESULTS_DIR = "results"

# -------------------------
# 1. COMMUNITY INTERACTION CSV
# -------------------------
def community_interaction(subject):

    print(f"\n🔥 Community Interaction: {subject}")

    G = load_graph(subject)

    df = pd.read_csv(f"data/{subject}_communities.csv")
    partition = dict(zip(df["author"], df["community"]))

    interaction = defaultdict(int)

    for u, v in G.edges():

        c1 = partition.get(u)
        c2 = partition.get(v)

        if c1 != c2:
            interaction[(c1, c2)] += 1

    top = sorted(interaction.items(), key=lambda x: x[1], reverse=True)[:10]

    results = []

    for (c1, c2), count in top:
        print(f"Community {c1} ↔ {c2}: {count}")

        results.append({
            "community_1": c1,
            "community_2": c2,
            "edges": count
        })

    df_out = pd.DataFrame(results)
    df_out.to_csv(f"{RESULTS_DIR}/{subject}_community_interaction.csv", index=False)

    return df_out


# -------------------------
# 2. COMMUNITY GRAPH (🔥 THIS ONE)
# -------------------------
def build_community_graph(subject):

    print(f"\n🌐 Building community graph for {subject}")

    G = load_graph(subject)

    df = pd.read_csv(f"data/{subject}_communities.csv")
    partition = dict(zip(df["author"], df["community"]))

    CG = nx.Graph()

    for u, v in G.edges():

        c1 = partition.get(u)
        c2 = partition.get(v)

        if c1 != c2:

            if CG.has_edge(c1, c2):
                CG[c1][c2]["weight"] += 1
            else:
                CG.add_edge(c1, c2, weight=1)

    nx.write_gexf(CG, f"results/{subject}_community_graph.gexf")

    print(f"✅ Saved: results/{subject}_community_graph.gexf")

    return CG