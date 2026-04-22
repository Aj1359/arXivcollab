import pandas as pd
import networkx as nx
from src.utils import load_graph, load_communities

def subject_report(subject):

    print(f"\n===== {subject.upper()} REPORT =====")

    G = load_graph(subject)
    partition = load_communities(subject)

    # BASIC
    print("\n--- BASIC ---")
    print("Nodes:", G.number_of_nodes())
    print("Edges:", G.number_of_edges())
    print("Density:", nx.density(G))
    print("Clustering:", nx.average_clustering(G))

    # COMPONENTS
    comps = list(nx.connected_components(G))
    print("Components:", len(comps))

    largest = max(comps, key=len)
    print("Largest component:", len(largest))

    # DEGREE
    degrees = [d for _, d in G.degree()]
    print("Avg degree:", sum(degrees)/len(degrees))
    print("Max degree:", max(degrees))

    # TOP AUTHORS
    print("\n--- TOP AUTHORS ---")
    deg = nx.degree_centrality(G)
    top = sorted(deg.items(), key=lambda x: x[1], reverse=True)[:5]

    for a, v in top:
        print(a, v)

    # COMMUNITY INFO
    print("\n--- COMMUNITIES ---")
    sizes = pd.Series(partition).value_counts()

    print("Total communities:", len(sizes))
    print("Largest community size:", sizes.iloc[0])

    # INTRA vs INTER EDGES
    intra = 0
    inter = 0

    for u, v in G.edges():
        if partition[u] == partition[v]:
            intra += 1
        else:
            inter += 1

    print("Intra edges:", intra)
    print("Inter edges:", inter)

    return {
        "subject": subject,
        "nodes": G.number_of_nodes(),
        "edges": G.number_of_edges(),
        "density": nx.density(G),
        "components": len(comps),
        "largest_component": len(largest),
        "avg_degree": sum(degrees)/len(degrees),
        "communities": len(sizes),
        "intra_edges": intra,
        "inter_edges": inter
    }