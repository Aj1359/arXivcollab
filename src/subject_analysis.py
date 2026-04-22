import pandas as pd
import networkx as nx
import matplotlib.pyplot as plt
from src.utils import load_graph, load_communities

def analyze_subject(subject):

    print(f"\n==============================")
    print(f"RUNNING FOR {subject.upper()}")
    print(f"==============================")

    G = load_graph(subject)
    partition = load_communities(subject)

    results = {}

    # BASIC INFO
    print("\n--- BASIC INFO ---")
    print("Nodes:", G.number_of_nodes())
    print("Edges:", G.number_of_edges())

    results["nodes"] = G.number_of_nodes()
    results["edges"] = G.number_of_edges()
    results["density"] = nx.density(G)
    results["clustering"] = nx.average_clustering(G)

    # TOP K NODES
    print("\n--- TOP K NODES ---")
    deg = nx.degree_centrality(G)
    top = sorted(deg.items(), key=lambda x: x[1], reverse=True)[:10]

    for a, v in top:
        print(a, v)

    # DEGREE DISTRIBUTION
    degrees = [d for _, d in G.degree()]

    plt.figure()
    plt.hist(degrees, bins=50)
    plt.title(f"{subject} Degree Distribution")
    plt.savefig(f"data/{subject}_degree.png")
    plt.close()

    # COMPONENTS
    comps = list(nx.connected_components(G))
    results["num_components"] = len(comps)

    # SAVE
    pd.DataFrame([results]).to_csv(f"data/{subject}_analysis.csv", index=False)

    return results