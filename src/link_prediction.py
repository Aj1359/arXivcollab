import networkx as nx
import pandas as pd
import random
import heapq
from src.utils import load_graph

def link_prediction(subject, sample_size=5000, top_k=50):

    print(f"\n Running link prediction for {subject}")

    G = load_graph(subject)

    print("Nodes:", G.number_of_nodes(), "Edges:", G.number_of_edges())

    # -------------------------
    # 🔥 HIGH-DEGREE FILTER (CRITICAL)
    # -------------------------
    high_nodes = sorted(G.degree, key=lambda x: x[1], reverse=True)[:1000]
    nodes = [n for n, _ in high_nodes]

    print("Using high-degree nodes:", len(nodes))

    # -------------------------
    # SAMPLE PAIRS
    # -------------------------
    pairs = set()
    pairs = set()

    max_possible = len(nodes) * (len(nodes) - 1) // 2
    sample_size = min(sample_size, max_possible // 2)

    print("Adjusted sample size:", sample_size)

    attempts = 0
    max_attempts = sample_size * 10  # safety break

    while len(pairs) < sample_size and attempts < max_attempts:
        u = random.choice(nodes)
        v = random.choice(nodes)

        if u != v and not G.has_edge(u, v):
            pairs.add((u, v))

        attempts += 1

    print("Sampled pairs:", len(pairs))
    

    # -------------------------
    # COMPUTE
    # -------------------------
    preds = nx.adamic_adar_index(G, pairs)

    top_preds = []
    count = 0

    for u, v, score in preds:

        count += 1
        if count % 1000 == 0:
            print("Processed:", count)

        if len(top_preds) < top_k:
            heapq.heappush(top_preds, (score, u, v))
        else:
            heapq.heappushpop(top_preds, (score, u, v))

    # -------------------------
    # SAVE
    # -------------------------
    if len(top_preds) == 0:
        print(" No predictions found")
        return None

    top_preds = sorted(top_preds, reverse=True)

    df = pd.DataFrame([
        {"author1": u, "author2": v, "score": score}
        for score, u, v in top_preds
    ])

    df.to_csv(f"results/{subject}_link_prediction.csv", index=False)

    print(f"Saved {len(df)} predictions")

    return df