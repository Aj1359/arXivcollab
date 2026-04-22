import networkx as nx
from collections import Counter

def community_analysis(G, partition):

    print("\n--- COMMUNITY ANALYSIS ---")

    community_sizes = Counter(partition.values())

    important = [c for c, s in community_sizes.items() if s > 50]

    for c in important:
        nodes = [n for n in G.nodes() if partition.get(n) == c]
        subG = G.subgraph(nodes)

        print(f"\nCommunity {c}")
        print("Nodes:", len(nodes))
        print("Density:", nx.density(subG))