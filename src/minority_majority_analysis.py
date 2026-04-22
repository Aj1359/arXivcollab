"""
minority_majority_analysis.py
==============================================
Deep analysis of MINORITY vs MAJORITY subject presence
in every community of the combined ArXiv co-authorship graph.

Outputs (all saved to results/minority_majority/):
  - community_roles.csv          : per-community dominant / minority subjects
  - subject_minority_stats.csv   : how often each subject is minority vs majority
  - cross_subject_affinity.csv   : how often pairs of subjects co-occur in same community
  - minority_invasion_events.csv : communities where minority fraction > 10%
  - diversity_index.csv          : Shannon entropy per community (novelty metric)
  - subject_role_summary.png     : bar chart – majority vs minority counts per subject
  - minority_heatmap.png         : heatmap of minority co-occurrence counts
  - diversity_distribution.png   : histogram of per-community Shannon entropy
"""

import os
import math
import itertools
from collections import defaultdict

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import seaborn as sns


# ─────────────────────────────────────────────
#  Paths
# ─────────────────────────────────────────────
DATA_DIR    = "data"
RESULTS_DIR = os.path.join("results", "minority_majority")
os.makedirs(RESULTS_DIR, exist_ok=True)

COMMUNITY_CSV = os.path.join(DATA_DIR, "community_subject_analysis.csv")

SUBJECTS = ["physics", "cs", "math", "qbio", "qfin", "stat", "eess", "econ"]

SUBJECT_COLORS = {
    "physics": "#4e79a7",
    "cs":      "#f28e2b",
    "math":    "#e15759",
    "qbio":    "#76b7b2",
    "qfin":    "#59a14f",
    "stat":    "#edc948",
    "eess":    "#b07aa1",
    "econ":    "#ff9da7",
}

# ─────────────────────────────────────────────
#  Load
# ─────────────────────────────────────────────
def load_data():
    df = pd.read_csv(COMMUNITY_CSV)
    # community, subject, count, fraction
    return df


# ─────────────────────────────────────────────
#  1. Per-community role classification
# ─────────────────────────────────────────────
def classify_community_roles(df, majority_thresh=0.50, minority_thresh=0.10):
    """
    For each community:
      - MAJORITY  : subject with highest fraction (if >= majority_thresh → 'dominant')
      - MINORITY  : any subject with fraction >= minority_thresh but < majority_thresh
      - TRACE     : fraction < minority_thresh
    Returns a DataFrame of per-community role rows.
    """
    rows = []
    for comm_id, grp in df.groupby("community"):
        total_members = grp["count"].sum()
        dominant_row  = grp.loc[grp["fraction"].idxmax()]
        dominant_subj = dominant_row["subject"]
        dominant_frac = dominant_row["fraction"]

        num_subjects  = len(grp)
        subjects_list = list(grp["subject"])

        # Shannon entropy (diversity)
        fracs = grp["fraction"].values
        fracs = fracs[fracs > 0]
        entropy = -np.sum(fracs * np.log2(fracs)) if len(fracs) > 1 else 0.0

        for _, r in grp.iterrows():
            subj = r["subject"]
            frac = r["fraction"]
            cnt  = r["count"]

            if frac == dominant_frac and subj == dominant_subj:
                role = "MAJORITY"
            elif frac >= minority_thresh:
                role = "MINORITY"
            else:
                role = "TRACE"

            rows.append({
                "community":       comm_id,
                "subject":         subj,
                "count":           cnt,
                "fraction":        frac,
                "role":            role,
                "dominant_subject":dominant_subj,
                "dominant_fraction":dominant_frac,
                "num_subjects":    num_subjects,
                "total_members":   total_members,
                "shannon_entropy": round(entropy, 4),
                "is_mixed":        num_subjects > 1,
            })

    return pd.DataFrame(rows)


# ─────────────────────────────────────────────
#  2. Subject-level minority / majority stats
# ─────────────────────────────────────────────
def subject_level_stats(roles_df):
    stats = []
    for subj in SUBJECTS:
        sub = roles_df[roles_df["subject"] == subj]
        if sub.empty:
            continue
        majority_comms  = (sub["role"] == "MAJORITY").sum()
        minority_comms  = (sub["role"] == "MINORITY").sum()
        trace_comms     = (sub["role"] == "TRACE").sum()
        total_comms     = len(sub)

        # communities where this subject is minority – avg fraction there
        min_rows = sub[sub["role"] == "MINORITY"]
        avg_minority_frac = round(min_rows["fraction"].mean(), 4) if not min_rows.empty else 0.0

        # communities where it is majority – avg fraction
        maj_rows = sub[sub["role"] == "MAJORITY"]
        avg_majority_frac = round(maj_rows["fraction"].mean(), 4) if not maj_rows.empty else 0.0

        # avg total_members of communities where it is minority
        avg_minority_comm_size = round(min_rows["total_members"].mean(), 1) if not min_rows.empty else 0.0

        stats.append({
            "subject":              subj,
            "total_communities":    total_comms,
            "majority_count":       majority_comms,
            "minority_count":       minority_comms,
            "trace_count":          trace_comms,
            "majority_pct":         round(100 * majority_comms / total_comms, 1) if total_comms else 0,
            "minority_pct":         round(100 * minority_comms / total_comms, 1) if total_comms else 0,
            "avg_minority_fraction":avg_minority_frac,
            "avg_majority_fraction":avg_majority_frac,
            "avg_minority_comm_size": avg_minority_comm_size,
        })

    return pd.DataFrame(stats).sort_values("minority_count", ascending=False)


# ─────────────────────────────────────────────
#  3. Cross-subject affinity matrix
# ─────────────────────────────────────────────
def compute_affinity(df):
    """
    Count how many communities contain both subject A and subject B.
    (regardless of majority/minority role)
    """
    affinity = defaultdict(int)
    for comm_id, grp in df.groupby("community"):
        subjects = list(grp["subject"])
        if len(subjects) < 2:
            continue
        for a, b in itertools.combinations(sorted(subjects), 2):
            affinity[(a, b)] += 1

    rows = [{"subject_a": a, "subject_b": b, "shared_communities": cnt}
            for (a, b), cnt in affinity.items()]
    aff_df = pd.DataFrame(rows).sort_values("shared_communities", ascending=False)
    return aff_df


def affinity_matrix(aff_df):
    mat = pd.DataFrame(0, index=SUBJECTS, columns=SUBJECTS, dtype=int)
    for _, r in aff_df.iterrows():
        a, b, cnt = r["subject_a"], r["subject_b"], int(r["shared_communities"])
        if a in mat.index and b in mat.columns:
            mat.loc[a, b] = cnt
            mat.loc[b, a] = cnt
    return mat


# ─────────────────────────────────────────────
#  4. Minority invasion events
# ─────────────────────────────────────────────
def minority_invasion_events(roles_df, invasion_thresh=0.15):
    """
    Communities where a minority subject holds >= invasion_thresh fraction.
    These are 'contested' communities — meaningful cross-discipline presence.
    """
    inv = roles_df[
        (roles_df["role"] == "MINORITY") & (roles_df["fraction"] >= invasion_thresh)
    ].copy()
    inv = inv.sort_values("fraction", ascending=False)
    return inv


# ─────────────────────────────────────────────
#  5. Per-community diversity index (Shannon)
# ─────────────────────────────────────────────
def diversity_per_community(df):
    rows = []
    for comm_id, grp in df.groupby("community"):
        fracs = grp["fraction"].values
        fracs = fracs[fracs > 0]
        entropy = -np.sum(fracs * np.log2(fracs)) if len(fracs) > 1 else 0.0
        dominant = grp.loc[grp["fraction"].idxmax(), "subject"]
        size     = grp["count"].sum()
        n_subj   = len(grp)
        rows.append({
            "community":      comm_id,
            "shannon_entropy":round(entropy, 4),
            "num_subjects":   n_subj,
            "total_members":  size,
            "dominant_subject": dominant,
        })
    div_df = pd.DataFrame(rows).sort_values("shannon_entropy", ascending=False)
    return div_df


# ─────────────────────────────────────────────
#  6. Gini coefficient of subject dominance
#     Novel metric: how unequal is subject presence across communities?
# ─────────────────────────────────────────────
def gini_subject_dominance(roles_df):
    """
    For each subject, collect all fraction values where it appears.
    Compute Gini coefficient over those fractions.
    High Gini → subject dominates some communities strongly, absent in others.
    Low Gini  → subject has uniform presence across communities.
    """
    gini_rows = []
    for subj in SUBJECTS:
        fracs = roles_df[roles_df["subject"] == subj]["fraction"].values
        if len(fracs) < 2:
            continue
        fracs = np.sort(fracs)
        n = len(fracs)
        index = np.arange(1, n + 1)
        gini = (2 * np.sum(index * fracs) / (n * np.sum(fracs))) - (n + 1) / n
        gini_rows.append({"subject": subj, "gini_dominance": round(float(gini), 4),
                          "n_communities": n,
                          "mean_fraction": round(float(np.mean(fracs)), 4),
                          "max_fraction":  round(float(np.max(fracs)),  4)})
    return pd.DataFrame(gini_rows).sort_values("gini_dominance", ascending=False)


# ─────────────────────────────────────────────
#  Plotting helpers
# ─────────────────────────────────────────────
def plot_subject_role_summary(stats_df):
    fig, ax = plt.subplots(figsize=(11, 6))
    x = np.arange(len(stats_df))
    w = 0.28
    colors = [SUBJECT_COLORS.get(s, "#888") for s in stats_df["subject"]]

    bars_maj = ax.bar(x - w, stats_df["majority_count"], width=w, label="Majority",
                      color=[c + "cc" for c in colors] if False else
                      [mcolors.to_rgba(c, 0.9) for c in colors])
    bars_min = ax.bar(x,     stats_df["minority_count"], width=w, label="Minority",
                      color=[mcolors.to_rgba(c, 0.55) for c in colors])
    bars_tr  = ax.bar(x + w, stats_df["trace_count"],   width=w, label="Trace (<10%)",
                      color=[mcolors.to_rgba(c, 0.25) for c in colors])

    ax.set_xticks(x)
    ax.set_xticklabels(stats_df["subject"], fontsize=12)
    ax.set_ylabel("Number of Communities", fontsize=12)
    ax.set_title("Subject Role Distribution Across Communities\n(Majority / Minority / Trace)", fontsize=14, pad=14)
    ax.legend(fontsize=11)
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "subject_role_summary.png"), dpi=150)
    plt.close()
    print("  [saved] subject_role_summary.png")


def plot_minority_heatmap(mat):
    fig, ax = plt.subplots(figsize=(9, 7))
    mask = mat == 0
    sns.heatmap(mat, annot=True, fmt="d", cmap="YlOrRd",
                linewidths=0.5, ax=ax, mask=mask,
                cbar_kws={"label": "# Shared communities"})
    ax.set_title("Cross-Subject Community Co-occurrence Heatmap\n(how many communities each pair shares)", fontsize=13)
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "minority_heatmap.png"), dpi=150)
    plt.close()
    print("  [saved] minority_heatmap.png")


def plot_diversity_distribution(div_df):
    fig, axes = plt.subplots(1, 2, figsize=(13, 5))

    # histogram of entropy
    mixed = div_df[div_df["num_subjects"] > 1]["shannon_entropy"]
    axes[0].hist(mixed, bins=30, color="#4e79a7", edgecolor="white")
    axes[0].set_title(f"Shannon Entropy Distribution\n(mixed communities only, n={len(mixed)})", fontsize=12)
    axes[0].set_xlabel("Shannon Entropy (bits)")
    axes[0].set_ylabel("# Communities")
    axes[0].axvline(mixed.mean(), color="red", linestyle="--", label=f"Mean={mixed.mean():.2f}")
    axes[0].legend()

    # scatter: entropy vs community size
    axes[1].scatter(div_df["total_members"], div_df["shannon_entropy"],
                    c=[SUBJECT_COLORS.get(s, "#aaa") for s in div_df["dominant_subject"]],
                    alpha=0.6, s=30, edgecolors="none")
    axes[1].set_xscale("log")
    axes[1].set_title("Community Size vs. Diversity (Shannon Entropy)\nColored by dominant subject", fontsize=12)
    axes[1].set_xlabel("Community Size (log scale)")
    axes[1].set_ylabel("Shannon Entropy")

    # legend for colors
    handles = [plt.Line2D([0], [0], marker='o', color='w',
                          markerfacecolor=SUBJECT_COLORS[s], markersize=9, label=s)
               for s in SUBJECTS if s in SUBJECT_COLORS]
    axes[1].legend(handles=handles, fontsize=8, loc="upper left", ncol=2)

    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "diversity_distribution.png"), dpi=150)
    plt.close()
    print("  [saved] diversity_distribution.png")


def plot_gini_chart(gini_df):
    fig, ax = plt.subplots(figsize=(9, 5))
    colors = [SUBJECT_COLORS.get(s, "#888") for s in gini_df["subject"]]
    bars = ax.barh(gini_df["subject"], gini_df["gini_dominance"], color=colors, edgecolor="white")
    ax.set_xlabel("Gini Coefficient of Subject Dominance", fontsize=12)
    ax.set_title("Subject Dominance Inequality (Gini Index)\nHigher = more unequal presence across communities", fontsize=13)
    ax.axvline(gini_df["gini_dominance"].mean(), color="black",
               linestyle="--", linewidth=1.2, label="Mean Gini")
    ax.legend(fontsize=10)
    for bar, (_, row) in zip(bars, gini_df.iterrows()):
        ax.text(bar.get_width() + 0.005, bar.get_y() + bar.get_height() / 2,
                f'n={row["n_communities"]}', va="center", fontsize=9)
    plt.tight_layout()
    plt.savefig(os.path.join(RESULTS_DIR, "gini_dominance.png"), dpi=150)
    plt.close()
    print("  [saved] gini_dominance.png")


def print_banner(title):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


# ─────────────────────────────────────────────
#  MAIN
# ─────────────────────────────────────────────
def main():
    print("\n[minority_majority_analysis] Starting…")
    df = load_data()
    print(f"  Loaded {len(df)} rows from community_subject_analysis.csv")
    print(f"  Communities: {df['community'].nunique()}")

    # ── 1. Role classification ──
    print_banner("1. Classifying Community Roles")
    roles_df = classify_community_roles(df, majority_thresh=0.50, minority_thresh=0.10)
    roles_df.to_csv(os.path.join(RESULTS_DIR, "community_roles.csv"), index=False)
    print(f"  Total role entries: {len(roles_df)}")
    print(f"  MAJORITY rows : {(roles_df['role']=='MAJORITY').sum()}")
    print(f"  MINORITY rows : {(roles_df['role']=='MINORITY').sum()}")
    print(f"  TRACE rows    : {(roles_df['role']=='TRACE').sum()}")

    # mixed community count
    mixed_comms = roles_df[roles_df["is_mixed"]]["community"].nunique()
    total_comms = roles_df["community"].nunique()
    print(f"  Mixed communities (>1 subject): {mixed_comms} / {total_comms} "
          f"({100*mixed_comms/total_comms:.1f}%)")

    # ── 2. Subject stats ──
    print_banner("2. Subject-Level Stats")
    stats_df = subject_level_stats(roles_df)
    stats_df.to_csv(os.path.join(RESULTS_DIR, "subject_minority_stats.csv"), index=False)
    print(stats_df.to_string(index=False))

    # ── 3. Cross-subject affinity ──
    print_banner("3. Cross-Subject Affinity")
    aff_df = compute_affinity(df)
    aff_df.to_csv(os.path.join(RESULTS_DIR, "cross_subject_affinity.csv"), index=False)
    print("Top 15 subject pairs by shared communities:")
    print(aff_df.head(15).to_string(index=False))

    mat = affinity_matrix(aff_df)
    mat.to_csv(os.path.join(RESULTS_DIR, "affinity_matrix.csv"))

    # ── 4. Minority invasion events ──
    print_banner("4. Minority Invasion Events (fraction >= 15%)")
    inv_df = minority_invasion_events(roles_df, invasion_thresh=0.15)
    inv_df.to_csv(os.path.join(RESULTS_DIR, "minority_invasion_events.csv"), index=False)
    print(f"  Total invasion events: {len(inv_df)}")
    print("\n  Top 20 strongest minority invasions:")
    print(inv_df[["community","subject","fraction","dominant_subject",
                  "total_members","shannon_entropy"]].head(20).to_string(index=False))

    # ── 5. Diversity index ──
    print_banner("5. Per-Community Shannon Entropy (Diversity)")
    div_df = diversity_per_community(df)
    div_df.to_csv(os.path.join(RESULTS_DIR, "diversity_index.csv"), index=False)
    print("Top 20 most diverse communities:")
    print(div_df.head(20).to_string(index=False))
    mixed_mask = div_df["num_subjects"] > 1
    print(f"\n  Mean entropy (mixed comms): {div_df[mixed_mask]['shannon_entropy'].mean():.4f} bits")
    print(f"  Max entropy : {div_df['shannon_entropy'].max():.4f} bits "
          f"(community {div_df.iloc[0]['community']})")

    # ── 6. Gini coefficient ──
    print_banner("6. Gini Coefficient of Subject Dominance (Novel Metric)")
    gini_df = gini_subject_dominance(roles_df)
    gini_df.to_csv(os.path.join(RESULTS_DIR, "gini_dominance.csv"), index=False)
    print(gini_df.to_string(index=False))
    print("\n  Interpretation: High Gini → subject dominates strongly in some communities")
    print("  and is absent or trace in others (polarized presence).")
    print("  Low Gini → more uniform presence across communities.")

    # ── Plots ──
    print_banner("Generating Plots")
    plot_subject_role_summary(stats_df)
    plot_minority_heatmap(mat)
    plot_diversity_distribution(div_df)
    plot_gini_chart(gini_df)

    print("\n[DONE] All results saved to:", RESULTS_DIR)


if __name__ == "__main__":
    main()
