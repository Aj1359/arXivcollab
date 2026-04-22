"""
visualize_3d_combined.py
================================================
3D Interactive Visualization of the Combined ArXiv Co-authorship Graph.

What it does:
  - Loads the combined graph (combined_graph_with_subjects.gexf or combined_graph.gexf)
  - Samples a representative subgraph for visual clarity
  - Lays out nodes in 3D using spring layout (or force-directed)
  - Colors nodes by their PRIMARY subject
  - Sizes nodes by degree
  - Draws edges as 3D line traces
  - Saves an interactive HTML file (open in any browser — no server needed)
  - Also renders a static PNG snapshot

Output:
  results/3d_viz/combined_3d_graph.html   ← interactive (Plotly)
  results/3d_viz/combined_3d_graph.png    ← static snapshot

Requirements:  pip install plotly networkx pandas numpy
"""

import os
import random
import math

import networkx as nx
import pandas as pd
import numpy as np

try:
    import plotly.graph_objects as go
    import plotly.io as pio
    PLOTLY_OK = True
except ImportError:
    PLOTLY_OK = False
    print("[WARN] plotly not found. Run:  pip install plotly")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

# ─────────────────────────────────────────────────────────────────
#  Config
# ─────────────────────────────────────────────────────────────────
DATA_DIR    = "data"
RESULTS_DIR = os.path.join("results", "3d_viz")
os.makedirs(RESULTS_DIR, exist_ok=True)

# Which combined GEXF to load (prefer the one with subjects)
GEXF_CANDIDATES = [
    os.path.join(DATA_DIR, "combined_graph_with_subjects.gexf"),
    os.path.join(DATA_DIR, "combined_graph.gexf"),
]

# Max nodes to show (sampling for speed; increase if you have a powerful machine)
MAX_NODES = 1500
SEED      = 42

SUBJECT_COLORS = {
    "physics": "#4e79a7",
    "cs":      "#f28e2b",
    "math":    "#e15759",
    "qbio":    "#76b7b2",
    "qfin":    "#59a14f",
    "stat":    "#edc948",
    "eess":    "#b07aa1",
    "econ":    "#ff9da7",
    "unknown": "#cccccc",
}

SUBJECTS = list(SUBJECT_COLORS.keys())


# ─────────────────────────────────────────────────────────────────
#  Load graph
# ─────────────────────────────────────────────────────────────────
def load_combined_graph():
    for path in GEXF_CANDIDATES:
        if os.path.exists(path):
            print(f"  Loading: {path}")
            G = nx.read_gexf(path)
            print(f"  Nodes: {G.number_of_nodes()}, Edges: {G.number_of_edges()}")
            return G
    raise FileNotFoundError("No combined graph GEXF found in data/")


# ─────────────────────────────────────────────────────────────────
#  Assign subject labels
# ─────────────────────────────────────────────────────────────────
def assign_subjects(G, communities_csv=None):
    """
    Try to assign a primary subject to each node.
    Strategy (in order):
      1. Node attribute 'subject' in the GEXF
      2. community_subject_analysis.csv (community → dominant subject)
      3. subject-specific community CSVs (author → community → subject)
      4. Default 'unknown'
    """
    # Check built-in node attributes
    sample_node = next(iter(G.nodes()))
    attrs = G.nodes[sample_node]
    print(f"  Node attribute keys: {list(attrs.keys())}")

    node_subject = {}

    # 1. Try GEXF attribute 'subject'
    if "subject" in attrs:
        for n in G.nodes():
            subj = G.nodes[n].get("subject", "unknown")
            node_subject[n] = subj
        print(f"  Assigned subjects from GEXF 'subject' attribute.")
        return node_subject

    # 2. Build author→subject from per-subject communities CSVs
    author_subjects = {}
    for subj in ["physics","cs","math","qbio","qfin","stat","eess","econ"]:
        cpath = os.path.join(DATA_DIR, f"{subj}_communities.csv")
        if os.path.exists(cpath):
            df = pd.read_csv(cpath)
            for _, row in df.iterrows():
                author = row.get("author", None)
                if author and author not in author_subjects:
                    author_subjects[author] = subj

    found = 0
    for n in G.nodes():
        subj = author_subjects.get(n, "unknown")
        node_subject[n] = subj
        if subj != "unknown":
            found += 1

    print(f"  Assigned subjects via communities CSV: {found}/{G.number_of_nodes()} nodes labelled")
    return node_subject


# ─────────────────────────────────────────────────────────────────
#  Sample subgraph
# ─────────────────────────────────────────────────────────────────
def sample_subgraph(G, max_nodes, node_subject, seed=42):
    """
    Sample MAX_NODES nodes:
      - Proportional to subject counts so all subjects are represented
      - Bias toward high-degree nodes (hubs) for visual interest
    """
    random.seed(seed)

    # Group nodes by subject
    subj_nodes = {s: [] for s in SUBJECTS}
    for n in G.nodes():
        s = node_subject.get(n, "unknown")
        subj_nodes[s].append(n)

    total = G.number_of_nodes()
    target_per_subj = {}
    for s in SUBJECTS:
        prop = len(subj_nodes[s]) / total
        target_per_subj[s] = max(int(prop * max_nodes), min(10, len(subj_nodes[s])))

    # For each subject, pick nodes biased to high degree
    sampled = set()
    for s in SUBJECTS:
        cands = subj_nodes[s]
        if not cands:
            continue
        n_want = target_per_subj[s]
        cands_sorted = sorted(cands, key=lambda n: G.degree(n), reverse=True)
        # Take top 50% hubs + random remainder
        n_hub = max(1, n_want // 2)
        hubs  = cands_sorted[:n_hub * 2][:n_hub]
        rest  = cands_sorted[n_hub * 2:]
        random.shuffle(rest)
        picked = list(hubs) + rest[:max(0, n_want - n_hub)]
        sampled.update(picked[:n_want])

    # If still under max, pad
    remaining = [n for n in G.nodes() if n not in sampled]
    random.shuffle(remaining)
    sampled.update(remaining[:max(0, max_nodes - len(sampled))])

    sub = G.subgraph(list(sampled)).copy()
    print(f"  Sampled subgraph: {sub.number_of_nodes()} nodes, {sub.number_of_edges()} edges")
    return sub


# ─────────────────────────────────────────────────────────────────
#  3D Layout
# ─────────────────────────────────────────────────────────────────
def layout_3d(G, seed=42):
    """
    Use spring_layout with dim=3 for a 3D force-directed layout.
    For large graphs uses a quicker approximation.
    """
    n = G.number_of_nodes()
    print(f"  Computing 3D spring layout for {n} nodes…")
    if n <= 300:
        pos = nx.spring_layout(G, dim=3, seed=seed, iterations=80)
    else:
        # Start from random, fewer iterations
        pos = nx.spring_layout(G, dim=3, seed=seed, iterations=35, k=2/math.sqrt(n))
    return pos  # dict: node → np.array([x,y,z])


# ─────────────────────────────────────────────────────────────────
#  Plotly 3D interactive figure
# ─────────────────────────────────────────────────────────────────
def build_plotly_figure(G, pos, node_subject):
    nodes = list(G.nodes())
    degrees = dict(G.degree())
    max_deg = max(degrees.values()) if degrees else 1

    # ── Edge traces (grouped by subject pair for efficiency) ──
    edge_x, edge_y, edge_z = [], [], []
    for u, v in G.edges():
        if u in pos and v in pos:
            x0, y0, z0 = pos[u]
            x1, y1, z1 = pos[v]
            edge_x += [x0, x1, None]
            edge_y += [y0, y1, None]
            edge_z += [z0, z1, None]

    edge_trace = go.Scatter3d(
        x=edge_x, y=edge_y, z=edge_z,
        mode="lines",
        line=dict(color="rgba(150,150,150,0.18)", width=0.8),
        hoverinfo="none",
        name="Edges",
        showlegend=False,
    )

    # ── Node traces (one per subject for legend) ──
    subject_traces = []
    for subj in SUBJECTS:
        subj_nodes = [n for n in nodes if node_subject.get(n, "unknown") == subj and n in pos]
        if not subj_nodes:
            continue

        xs = [pos[n][0] for n in subj_nodes]
        ys = [pos[n][1] for n in subj_nodes]
        zs = [pos[n][2] for n in subj_nodes]
        sizes = [6 + 18 * (degrees.get(n, 0) / max_deg) for n in subj_nodes]
        labels = [f"<b>{n}</b><br>Subject: {subj}<br>Degree: {degrees.get(n,0)}"
                  for n in subj_nodes]

        trace = go.Scatter3d(
            x=xs, y=ys, z=zs,
            mode="markers",
            name=subj,
            marker=dict(
                size=sizes,
                color=SUBJECT_COLORS.get(subj, "#aaa"),
                opacity=0.85,
                line=dict(width=0.3, color="rgba(255,255,255,0.4)"),
            ),
            text=labels,
            hovertemplate="%{text}<extra></extra>",
        )
        subject_traces.append(trace)

    # ── Assemble ──
    fig = go.Figure(data=[edge_trace] + subject_traces)
    fig.update_layout(
        title=dict(
            text="<b>ArXiv Co-authorship Network — 3D Combined View</b><br>"
                 "<sup>Node size ∝ degree  |  Color = primary subject  |  "
                 f"Showing {len(nodes)} authors (sampled)</sup>",
            x=0.5, y=0.97,
            font=dict(size=18, color="#222"),
        ),
        scene=dict(
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            zaxis=dict(visible=False),
            bgcolor="rgb(10,10,20)",
        ),
        paper_bgcolor="rgb(10,10,20)",
        font=dict(color="#eee"),
        legend=dict(
            title=dict(text="Subject", font=dict(size=13)),
            bgcolor="rgba(30,30,40,0.85)",
            bordercolor="rgba(200,200,200,0.2)",
            borderwidth=1,
            font=dict(size=12),
        ),
        margin=dict(l=0, r=0, t=60, b=0),
        height=800,
    )
    return fig


# ─────────────────────────────────────────────────────────────────
#  Matplotlib static fallback (3D)
# ─────────────────────────────────────────────────────────────────
def save_static_3d(G, pos, node_subject, path):
    fig = plt.figure(figsize=(16, 11), facecolor="#0a0a14")
    ax  = fig.add_subplot(111, projection="3d", facecolor="#0a0a14")
    ax.set_axis_off()

    degrees  = dict(G.degree())
    max_deg  = max(degrees.values()) if degrees else 1

    # Edges
    for u, v in G.edges():
        if u in pos and v in pos:
            xs = [pos[u][0], pos[v][0]]
            ys = [pos[u][1], pos[v][1]]
            zs = [pos[u][2], pos[v][2]]
            ax.plot(xs, ys, zs, color="white", alpha=0.06, linewidth=0.4)

    # Nodes
    for subj in SUBJECTS:
        snodes = [n for n in G.nodes() if node_subject.get(n, "unknown") == subj and n in pos]
        if not snodes:
            continue
        xs = [pos[n][0] for n in snodes]
        ys = [pos[n][1] for n in snodes]
        zs = [pos[n][2] for n in snodes]
        sizes = [20 + 200 * (degrees.get(n, 0) / max_deg) for n in snodes]
        ax.scatter(xs, ys, zs, s=sizes, c=SUBJECT_COLORS.get(subj, "#aaa"),
                   alpha=0.80, linewidths=0, label=subj, depthshade=True)

    ax.legend(loc="upper left", framealpha=0.3, labelcolor="white",
              fontsize=10, markerscale=1.2, facecolor="#111")
    ax.set_title("ArXiv Co-authorship Network — 3D Combined View\n"
                 f"({len(list(G.nodes()))} nodes sampled, node size ∝ degree)",
                 color="white", fontsize=14, pad=12)

    plt.tight_layout()
    plt.savefig(path, dpi=140, facecolor="#0a0a14")
    plt.close()
    print(f"  [saved static] {path}")


# ─────────────────────────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────────────────────────
def main():
    print("\n[visualize_3d_combined] Starting…")

    # Load
    G = load_combined_graph()

    # Assign subjects
    node_subject = assign_subjects(G)

    # Subject distribution
    from collections import Counter
    dist = Counter(node_subject.values())
    print("  Subject distribution in combined graph:")
    for s, cnt in dist.most_common():
        print(f"    {s:10s}: {cnt:6d} nodes ({100*cnt/sum(dist.values()):.1f}%)")

    # Sample
    sub = sample_subgraph(G, MAX_NODES, node_subject, seed=SEED)
    sub_node_subject = {n: node_subject.get(n, "unknown") for n in sub.nodes()}

    # Layout
    pos = layout_3d(sub, seed=SEED)

    # Static PNG (always works, no extra deps beyond matplotlib)
    static_path = os.path.join(RESULTS_DIR, "combined_3d_graph.png")
    print("  Rendering static 3D PNG…")
    save_static_3d(sub, pos, sub_node_subject, static_path)

    # Interactive HTML via Plotly
    if PLOTLY_OK:
        print("  Building interactive Plotly figure…")
        fig = build_plotly_figure(sub, pos, sub_node_subject)
        html_path = os.path.join(RESULTS_DIR, "combined_3d_graph.html")
        pio.write_html(fig, file=html_path, auto_open=False)
        print(f"  [saved HTML] {html_path}")
    else:
        print("  [SKIP] Plotly not installed — skipping interactive HTML.\n"
              "  Run:  pip install plotly  then re-run this script.")

    print("\n[DONE] 3D visualizations saved to:", RESULTS_DIR)


if __name__ == "__main__":
    main()
