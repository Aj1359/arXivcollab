import os
import math
import random
from collections import defaultdict, Counter

import networkx as nx
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def load_graph_and_communities(subject):
    gpath = f"data/{subject}_graph.gexf"
    cpath = f"data/{subject}_communities.csv"
    if not os.path.exists(gpath):
        raise FileNotFoundError(gpath)

    G = nx.read_gexf(gpath)

    partition = {}
    community_nodes = defaultdict(list)

    if os.path.exists(cpath):
        df = pd.read_csv(cpath)
        partition = dict(zip(df["author"], df["community"]))

    for n in G.nodes():
        comm = partition.get(n, -1)
        community_nodes[comm].append(n)

    return G, partition, community_nodes


def community_edge_counts(G, partition):
    intra = Counter()
    interpair = Counter()

    for u, v in G.edges():
        cu = partition.get(u, -1)
        cv = partition.get(v, -1)
        if cu == cv:
            intra[cu] += 1
        else:
            a, b = sorted((cu, cv))
            interpair[(a, b)] += 1

    communities = set(list(intra.keys()) + [c for pair in interpair.keys() for c in pair])

    rows = []
    for comm in sorted(communities):
        intra_count = intra.get(comm, 0)
        inter_count = sum(count for pair, count in interpair.items() if comm in pair)
        rows.append({
            "community": comm,
            "intra_edges": intra_count,
            "inter_edges": inter_count,
            "total_edges": intra_count + inter_count,
        })

    df_comm = pd.DataFrame(rows)

    # pairwise matrix DataFrame
    pair_rows = []
    for (a, b), count in interpair.items():
        pair_rows.append({"comm_a": a, "comm_b": b, "edges": count})
    df_pairs = pd.DataFrame(pair_rows)

    return df_comm, df_pairs


def compute_topk_by_community(G, community_nodes, k=10):
    n = G.number_of_nodes()
    degree = dict(G.degree())

    # betweenness can be expensive; use approximation on large graphs
    if n > 2000:
        betweenness = nx.betweenness_centrality(G, k=200, seed=42)
    else:
        betweenness = nx.betweenness_centrality(G)

    closeness = nx.closeness_centrality(G)

    rows = []
    for comm, nodes in community_nodes.items():
        if not nodes:
            continue
        # rank nodes by degree
        by_degree = sorted(nodes, key=lambda x: degree.get(x, 0), reverse=True)[:k]
        by_bet = sorted(nodes, key=lambda x: betweenness.get(x, 0), reverse=True)[:k]

        for rank, node in enumerate(by_degree, start=1):
            rows.append({
                "community": comm,
                "method": "degree",
                "rank": rank,
                "node": node,
                "degree": degree.get(node, 0),
                "betweenness": betweenness.get(node, 0),
                "closeness": closeness.get(node, 0),
            })

        for rank, node in enumerate(by_bet, start=1):
            rows.append({
                "community": comm,
                "method": "betweenness",
                "rank": rank,
                "node": node,
                "degree": degree.get(node, 0),
                "betweenness": betweenness.get(node, 0),
                "closeness": closeness.get(node, 0),
            })

    df_topk = pd.DataFrame(rows)
    return df_topk, degree, betweenness, closeness


def pairwise_hops(G, nodes):
    rows = []
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            a = nodes[i]
            b = nodes[j]
            try:
                d = nx.shortest_path_length(G, a, b)
            except nx.NetworkXNoPath:
                d = math.inf
            rows.append({"node_a": a, "node_b": b, "hops": d})
    return pd.DataFrame(rows)


def robustness_simulation(G, measures, removal_sizes=[1, 5, 10, 20]):
    n = G.number_of_nodes()
    results = []

    centralities = {}
    if "degree" in measures:
        centralities["degree"] = dict(G.degree())
    if "betweenness" in measures:
        centralities["betweenness"] = nx.betweenness_centrality(G) if n <= 2000 else nx.betweenness_centrality(G, k=200, seed=42)
    if "closeness" in measures:
        centralities["closeness"] = nx.closeness_centrality(G)

    for measure, cent in centralities.items():
        sorted_nodes = sorted(cent.keys(), key=lambda x: cent.get(x, 0), reverse=True)
        for k in removal_sizes:
            k = min(k, len(sorted_nodes))
            to_remove = sorted_nodes[:k]
            G2 = G.copy()
            G2.remove_nodes_from(to_remove)

            if G2.number_of_nodes() == 0:
                metrics = {
                    "measure": measure,
                    "removed_k": k,
                    "nodes_left": 0,
                    "num_components": 0,
                    "largest_component": 0,
                    "avg_shortest_path": None,
                    "density": 0,
                    "avg_clustering": 0,
                }
            else:
                comps = list(nx.connected_components(G2))
                num_comp = len(comps)
                largest = max(comps, key=len)
                largest_size = len(largest)
                avg_sp = None
                if largest_size > 1:
                    try:
                        avg_sp = nx.average_shortest_path_length(G2.subgraph(largest))
                    except Exception:
                        avg_sp = None

                metrics = {
                    "measure": measure,
                    "removed_k": k,
                    "nodes_left": G2.number_of_nodes(),
                    "num_components": num_comp,
                    "largest_component": largest_size,
                    "avg_shortest_path": avg_sp,
                    "density": nx.density(G2),
                    "avg_clustering": nx.average_clustering(G2),
                }

            results.append(metrics)

    df = pd.DataFrame(results)
    return df


def degree_distribution(G, bins=50):
    degrees = [d for _, d in G.degree()]
    counts, edges = np.histogram(degrees, bins=bins)
    df = pd.DataFrame({"bin_left": edges[:-1], "bin_right": edges[1:], "count": counts})
    return df, degrees


def community_network_properties(G, community_nodes):
    rows = []
    for comm, nodes in community_nodes.items():
        if not nodes:
            continue
        sub = G.subgraph(nodes)
        comps = list(nx.connected_components(sub))
        largest = max(comps, key=len) if comps else set()
        largest_size = len(largest)
        avg_sp = None
        if largest_size > 1:
            try:
                avg_sp = nx.average_shortest_path_length(sub.subgraph(largest))
            except Exception:
                avg_sp = None

        rows.append({
            "community": comm,
            "nodes": sub.number_of_nodes(),
            "edges": sub.number_of_edges(),
            "density": nx.density(sub),
            "avg_clustering": nx.average_clustering(sub) if sub.number_of_nodes() > 0 else 0,
            "num_components": nx.number_connected_components(sub) if sub.number_of_nodes() > 0 else 0,
            "largest_component": largest_size,
            "avg_shortest_path_largest": avg_sp,
        })

    return pd.DataFrame(rows)


def run_icm(G, seeds, p=0.01, max_steps=50, seed_random=42):
    random.seed(seed_random)
    activated = set(seeds)
    newly_active = set(seeds)
    timeline = [len(activated)]

    while newly_active and len(timeline) < max_steps:
        new_ones = set()
        for u in newly_active:
            for v in G.neighbors(u):
                if v in activated:
                    continue
                if random.random() < p:
                    new_ones.add(v)
        newly_active = new_ones - activated
        activated |= newly_active
        timeline.append(len(activated))

    return timeline, activated


def run_ltm(G, seeds, thresholds=None, max_steps=50, seed_random=42):
    random.seed(seed_random)
    nodes = list(G.nodes())
    if thresholds is None:
        thresholds = {n: random.random() for n in nodes}

    # weights: for undirected graph, assume each neighbor has weight 1/deg(v)
    deg = dict(G.degree())
    activated = set(seeds)
    timeline = [len(activated)]

    while True and len(timeline) < max_steps:
        new_ones = set()
        for v in nodes:
            if v in activated:
                continue
            total = 0.0
            for u in G.neighbors(v):
                if u in activated:
                    # weight of u on v
                    w = 1.0 / deg[v] if deg[v] > 0 else 0
                    total += w
            if total >= thresholds.get(v, 1.0):
                new_ones.add(v)

        if not new_ones:
            break
        activated |= new_ones
        timeline.append(len(activated))

    return timeline, activated


def plot_degree_distribution(degrees, subject, outpath):
    plt.figure()
    plt.hist(degrees, bins=50)
    plt.title(f"{subject} Degree Distribution")
    plt.xlabel("Degree")
    plt.ylabel("Count")
    plt.savefig(outpath)
    plt.close()


def plot_robustness(df, subject, outpath):
    plt.figure()
    for measure in df['measure'].unique():
        sub = df[df['measure'] == measure]
        plt.plot(sub['removed_k'], sub['largest_component'] / (sub['nodes_left'] + sub['largest_component']), label=measure)
    plt.xlabel("Removed k")
    plt.ylabel("Largest component (relative)")
    plt.title(f"{subject} Robustness")
    plt.legend()
    plt.savefig(outpath)
    plt.close()


def plot_diffusion(timelines, labels, subject, outpath):
    plt.figure()
    for t, label in zip(timelines, labels):
        plt.plot(range(len(t)), t, label=label)
    plt.xlabel("Step")
    plt.ylabel("Cumulative activated")
    plt.title(f"{subject} Diffusion")
    plt.legend()
    plt.savefig(outpath)
    plt.close()


def analyze_subject_extended(subject, results_root="results", top_k=10):
    print(f"\nExtended analysis for: {subject}")
    G, partition, community_nodes = load_graph_and_communities(subject)
    outdir = os.path.join(results_root, subject)
    ensure_dir(outdir)

    # community edges
    df_comm, df_pairs = community_edge_counts(G, partition)
    df_comm.to_csv(os.path.join(outdir, f"{subject}_community_edges.csv"), index=False)
    df_pairs.to_csv(os.path.join(outdir, f"{subject}_community_pairwise_edges.csv"), index=False)

    # top-k
    df_topk, degree, betweenness, closeness = compute_topk_by_community(G, community_nodes, k=top_k)
    df_topk.to_csv(os.path.join(outdir, f"{subject}_topk_by_community.csv"), index=False)

    # pairwise hops among top-k in each community
    hop_rows = []
    for comm, group in df_topk[df_topk['method'] == 'degree'].groupby('community'):
        nodes = group['node'].tolist()
        if len(nodes) > 1:
            dfh = pairwise_hops(G, nodes)
            dfh['community'] = comm
            hop_rows.append(dfh)
    if hop_rows:
        pd.concat(hop_rows).to_csv(os.path.join(outdir, f"{subject}_topk_hops.csv"), index=False)

    # robustness
    df_rob = robustness_simulation(G, measures=['degree', 'betweenness', 'closeness'], removal_sizes=[1, 5, 10, 20])
    df_rob.to_csv(os.path.join(outdir, f"{subject}_robustness.csv"), index=False)
    try:
        plot_robustness(df_rob, subject, os.path.join(outdir, f"{subject}_robustness.png"))
    except Exception:
        pass

    # degree distribution
    df_degdist, degrees = degree_distribution(G)
    df_degdist.to_csv(os.path.join(outdir, f"{subject}_degree_distribution.csv"), index=False)
    plot_degree_distribution(degrees, subject, os.path.join(outdir, f"{subject}_degree_distribution.png"))

    # community properties
    df_props = community_network_properties(G, community_nodes)
    df_props.to_csv(os.path.join(outdir, f"{subject}_community_network_properties.csv"), index=False)

    # which community has max intra/inter
    max_intra = df_comm.sort_values('intra_edges', ascending=False).head(1)
    max_inter = df_comm.sort_values('inter_edges', ascending=False).head(1)
    summary = {
        'subject': subject,
        'nodes': G.number_of_nodes(),
        'edges': G.number_of_edges(),
        'max_intra_community': int(max_intra['community'].iloc[0]) if not max_intra.empty else None,
        'max_intra_edges': int(max_intra['intra_edges'].iloc[0]) if not max_intra.empty else 0,
        'max_inter_community': int(max_inter['community'].iloc[0]) if not max_inter.empty else None,
        'max_inter_edges': int(max_inter['inter_edges'].iloc[0]) if not max_inter.empty else 0,
    }
    pd.DataFrame([summary]).to_csv(os.path.join(outdir, f"{subject}_summary.csv"), index=False)

    # diffusion: run ICM and LTM using global top-k seeds (by degree)
    global_topk = sorted(degree.keys(), key=lambda x: degree.get(x, 0), reverse=True)[:top_k]
    timelines = []
    labels = []
    timeline_icm, activated_icm = run_icm(G, global_topk, p=0.01)
    timelines.append(timeline_icm)
    labels.append('ICM_p0.01')

    timeline_ltm, activated_ltm = run_ltm(G, global_topk)
    timelines.append(timeline_ltm)
    labels.append('LTM_random_thresholds')

    # save diffusion results
    pd.DataFrame({"step": list(range(len(timeline_icm))), "icm_cumulative": timeline_icm}).to_csv(os.path.join(outdir, f"{subject}_icm_p0.01.csv"), index=False)
    pd.DataFrame({"step": list(range(len(timeline_ltm))), "ltm_cumulative": timeline_ltm}).to_csv(os.path.join(outdir, f"{subject}_ltm.csv"), index=False)

    try:
        plot_diffusion(timelines, labels, subject, os.path.join(outdir, f"{subject}_diffusion.png"))
    except Exception:
        pass

    print(f"  → Results saved to: {outdir}")


if __name__ == '__main__':
    subjects = [
        "physics", "cs", "math", "qbio", "qfin", "stat", "eess", "econ"
    ]
    for s in subjects:
        try:
            analyze_subject_extended(s)
        except Exception as e:
            print(f"Error for {s}:", e)
