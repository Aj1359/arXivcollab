"""
centrality_10_analysis.py
================================================
Calculates 10 different centrality measures for nodes, identifies the top-k nodes 
in the major communities, and computes the structural relationship (avg shortest path)
between top-k nodes of different communities.

Outputs (saved to results/<subject>/):
  - <subject>_10_centralities_top_communities.csv
  - <subject>_cross_community_top_k_relations.csv
"""

import os
import networkx as nx
import pandas as pd
import numpy as np

DATA_DIR = "data"
RESULTS_DIR = "results"
SUBJECTS = ["physics", "cs", "math", "qbio", "qfin", "stat", "eess", "econ"]
TOP_K = 5
NUM_COMMUNITIES = 3  # Analyze the top 3 largest communities to save time

def compute_10_centralities(G, nodelist):
    """
    Compute 10 centrality measures for the subgraph induced by nodelist.
    Using subgraph ensures computation completes in reasonable time.
    """
    subG = G.subgraph(nodelist).copy()
    
    # Check if graph is isolated
    if subG.number_of_nodes() == 0:
        return {}

    metrics = {}
    
    print("      -> Degree...")
    metrics['Degree'] = nx.degree_centrality(subG)
    
    print("      -> Betweenness...")
    metrics['Betweenness'] = nx.betweenness_centrality(subG, k=min(100, subG.number_of_nodes()), seed=42)
    
    print("      -> Closeness...")
    metrics['Closeness'] = nx.closeness_centrality(subG)
    
    print("      -> Harmonic...")
    metrics['Harmonic'] = nx.harmonic_centrality(subG)
    
    print("      -> PageRank...")
    metrics['PageRank'] = nx.pagerank(subG, alpha=0.85)

    print("      -> Eigenvector...")
    try:
        metrics['Eigenvector'] = nx.eigenvector_centrality(subG, max_iter=1000)
    except:
        metrics['Eigenvector'] = {n: 0 for n in subG.nodes()}
        
    print("      -> Katz...")
    try:
        metrics['Katz'] = nx.katz_centrality_numpy(subG)
    except:
        metrics['Katz'] = {n: 0 for n in subG.nodes()}
        
    print("      -> Load...")
    metrics['Load'] = nx.load_centrality(subG)
    
    print("      -> Core Number...")
    metrics['CoreNumber'] = nx.core_number(subG)
    
    print("      -> Clustering...")
    metrics['Clustering'] = nx.clustering(subG)
    
    return metrics

def analyze_subject(subject):
    print(f"\n==============================")
    print(f"RUNNING 10-CENTRALITY FOR {subject.upper()}")
    print(f"==============================")

    gpath = os.path.join(DATA_DIR, subject, f"{subject}_graph.gexf")
    cpath = os.path.join(DATA_DIR, subject, f"{subject}_communities.csv")
    outdir = os.path.join(RESULTS_DIR, subject)
    
    if not os.path.exists(gpath) or not os.path.exists(cpath):
        print(f"Skipping {subject}: Data files not found.")
        return

    G = nx.read_gexf(gpath)
    df_comm = pd.read_csv(cpath)

    # Convert node types to match depending on GEXF
    g_nodes = list(G.nodes())
    if len(g_nodes) > 0 and type(g_nodes[0]) == str:
        df_comm['author'] = df_comm['author'].astype(str)

    # Find Top N Communities by size
    comm_sizes = df_comm['community'].value_counts()
    top_comms = comm_sizes.head(NUM_COMMUNITIES).index.tolist()

    all_node_metrics = []
    top_k_per_comm = {}

    for c in top_comms:
        print(f"  Analyzing Community: {c}")
        c_nodes = df_comm[df_comm['community'] == c]['author'].tolist()
        c_nodes = [n for n in c_nodes if n in G]
        
        cent_dict = compute_10_centralities(G, c_nodes)
        
        if not cent_dict:
            continue
            
        # Compile into dataframe rows
        for n in c_nodes:
            row = {'community': c, 'node': n}
            for measure_name, scores in cent_dict.items():
                row[measure_name] = scores.get(n, 0)
            all_node_metrics.append(row)
            
        # Get Top-K nodes for this community based on Degree
        degrees = cent_dict['Degree']
        top_k = sorted(degrees.keys(), key=lambda x: degrees[x], reverse=True)[:TOP_K]
        top_k_per_comm[c] = top_k

    if all_node_metrics:
        df_metrics = pd.DataFrame(all_node_metrics)
        df_metrics.to_csv(os.path.join(outdir, f"{subject}_10_centralities_top_communities.csv"), index=False)
        print(f"  -> Saved 10 centralities to {outdir}")

    # Now calculate relation between top K nodes of different communities
    print("  Calculating Cross-Community Top-K Relations...")
    relation_rows = []
    
    for i in range(len(top_comms)):
        for j in range(i + 1, len(top_comms)):
            c1 = top_comms[i]
            c2 = top_comms[j]
            nodes1 = top_k_per_comm.get(c1, [])
            nodes2 = top_k_per_comm.get(c2, [])
            
            total_paths = 0
            valid_paths = 0
            path_lengths = []
            direct_edges = 0
            
            for n1 in nodes1:
                for n2 in nodes2:
                    total_paths += 1
                    if G.has_edge(n1, n2):
                        direct_edges += 1
                        
                    try:
                        shortest = nx.shortest_path_length(G, source=n1, target=n2)
                        path_lengths.append(shortest)
                        valid_paths += 1
                    except nx.NetworkXNoPath:
                        pass
                        
            avg_hops = sum(path_lengths) / len(path_lengths) if path_lengths else np.inf
            reachability = valid_paths / total_paths if total_paths > 0 else 0
            
            relation_rows.append({
                'community_A': c1,
                'community_B': c2,
                'top_k_size': TOP_K,
                'direct_edges': direct_edges,
                'avg_hops': avg_hops,
                'reachable_fraction': reachability
            })

    if relation_rows:
        df_rel = pd.DataFrame(relation_rows)
        df_rel.to_csv(os.path.join(outdir, f"{subject}_cross_community_top_k_relations.csv"), index=False)
        print(f"  -> Saved relations to {outdir}")

if __name__ == '__main__':
    for s in SUBJECTS:
        analyze_subject(s)
    print("\n[DONE] Centrality analysis complete.")
