import arxiv
import pandas as pd
import time
import networkx as nx
import community.community_louvain as community_louvain
import matplotlib.pyplot as plt
from collections import defaultdict

# FULL PHYSICS + ASTRO SUBCATEGORIES
subcategories = [
    "astro-ph.CO", "astro-ph.EP", "astro-ph.GA",
    "astro-ph.HE", "astro-ph.IM", "astro-ph.SR",
    "cond-mat.stat-mech", "cond-mat.quant-gas", "cond-mat.mtrl-sci",
    "hep-th", "hep-ph", "hep-ex", "hep-lat",
    "gr-qc", "quant-ph", "nucl-th", "nucl-ex",
    "physics.optics", "physics.plasm-ph", "physics.data-an",
    "physics.flu-dyn", "physics.atom-ph"
]

data = []
for subcat in subcategories:
    print("Fetching:", subcat)
    search = arxiv.Search(query=f"cat:{subcat}")
    for result in search.results():
        data.append({
            "title": result.title,
            "authors": [a.name for a in result.authors],
            "subcategory": subcat,
            "subject": "physics"
        })
    time.sleep(3)

df = pd.DataFrame(data)
print("Total papers:", len(df))
df.to_csv("physics_full_dataset.csv", index=False)

G = nx.Graph()
author_subcats = {}
for _, row in df.iterrows():
    authors = row["authors"]
    subcat = row["subcategory"]
    for author in authors:
        if author not in author_subcats:
            author_subcats[author] = set()
        author_subcats[author].add(subcat)
    for i in range(len(authors)):
        for j in range(i+1, len(authors)):
            G.add_edge(authors[i], authors[j])
print("Nodes:", G.number_of_nodes())
print("Edges:", G.number_of_edges())

partition = community_louvain.best_partition(G)
print("Communities:", len(set(partition.values())))

communities = defaultdict(list)
for node, comm_id in partition.items():
    communities[comm_id].append(node)

betweenness = nx.betweenness_centrality(G)
top_bridges = sorted(betweenness.items(), key=lambda x: x[1], reverse=True)[:10]


# MATHEMATICS PIPELINE
math_subcategories = [
    "math.AC","math.AG","math.AP","math.AT","math.CA","math.CO",
    "math.CT","math.CV","math.DG","math.DS","math.FA","math.GM",
    "math.GN","math.GR","math.GT","math.HO","math.IT","math.KT",
    "math.LO","math.MG","math.MP","math.NA","math.NT","math.OA",
    "math.OC","math.PR","math.QA","math.RA","math.RT","math.SG",
    "math.SP","math.ST"
]

data_math = []
client = arxiv.Client(delay_seconds=30, num_retries=20)
for subcat in math_subcategories:
    print("Fetching:", subcat)
    search = arxiv.Search(query=f"cat:{subcat}")
    for result in client.results(search):
        data_math.append({
            "title": result.title,
            "authors": [a.name for a in result.authors],
            "subcategory": subcat,
            "subject": "math"
        })
    time.sleep(10)

df_math = pd.DataFrame(data_math)
print("Total Math Papers:", len(df_math))

G_math = nx.Graph()
for _, row in df_math.iterrows():
    authors = row["authors"]
    for i in range(len(authors)):
        for j in range(i+1, len(authors)):
            G_math.add_edge(authors[i], authors[j])
print("Math Nodes:", G_math.number_of_nodes())
print("Math Edges:", G_math.number_of_edges())

partition_math = community_louvain.best_partition(G_math)
print("Math Communities:", len(set(partition_math.values())))
df_math.to_csv("math_dataset.csv", index=False)
nx.write_gexf(G_math, "math_coauthor_graph.gexf")


# COMPUTER SCIENCE PIPELINE
cs_subcategories = [
    "cs.AI","cs.CL","cs.CC","cs.CE","cs.CG","cs.GT","cs.CV",
    "cs.CY","cs.CR","cs.DS","cs.DB","cs.DL","cs.DM","cs.DC",
    "cs.ET","cs.FL","cs.GL","cs.GR","cs.AR","cs.HC","cs.IR",
    "cs.IT","cs.LO","cs.LG","cs.MS","cs.MA","cs.MM","cs.NI",
    "cs.NE","cs.NA","cs.OS","cs.OH","cs.PF","cs.PL","cs.RO",
    "cs.SI","cs.SE","cs.SD","cs.SC","cs.SY"
]

data_cs = []
for subcat in cs_subcategories:
    print("Fetching:", subcat)
    search = arxiv.Search(query=f"cat:{subcat}")
    for result in search.results():
        data_cs.append({
            "title": result.title,
            "authors": [a.name for a in result.authors],
            "subcategory": subcat,
            "subject": "cs"
        })
    time.sleep(3)

df_cs = pd.DataFrame(data_cs)
print("Total CS Papers:", len(df_cs))

G_cs = nx.Graph()
for _, row in df_cs.iterrows():
    authors = row["authors"]
    for i in range(len(authors)):
        for j in range(i+1, len(authors)):
            G_cs.add_edge(authors[i], authors[j])
print("CS Nodes:", G_cs.number_of_nodes())
print("CS Edges:", G_cs.number_of_edges())

partition_cs = community_louvain.best_partition(G_cs)
print("CS Communities:", len(set(partition_cs.values())))
df_cs.to_csv("cs_dataset.csv", index=False)
nx.write_gexf(G_cs, "cs_coauthor_graph.gexf")


# Q-BIO PIPELINE
qbio_subcategories = [
    "q-bio.BM","q-bio.CB","q-bio.GN","q-bio.MN",
    "q-bio.NC","q-bio.OT","q-bio.PE","q-bio.QM",
    "q-bio.SC","q-bio.TO"
]

data_qbio = []
for subcat in qbio_subcategories:
    print("Fetching:", subcat)
    search = arxiv.Search(query=f"cat:{subcat}")
    for result in search.results():
        data_qbio.append({
            "title": result.title,
            "authors": [a.name for a in result.authors],
            "subcategory": subcat
        })
    time.sleep(3)

df_qbio = pd.DataFrame(data_qbio)

G_qbio = nx.Graph()
for _, row in df_qbio.iterrows():
    authors = row["authors"]
    for i in range(len(authors)):
        for j in range(i+1, len(authors)):
            G_qbio.add_edge(authors[i], authors[j])

partition_qbio = community_louvain.best_partition(G_qbio)

df_qbio.to_csv("qbio_dataset.csv", index=False)
nx.write_gexf(G_qbio, "qbio_graph.gexf")


# Q-FIN PIPELINE
qfin_subcategories = [
    "q-fin.CP","q-fin.EC","q-fin.GN","q-fin.MF",
    "q-fin.PM","q-fin.PR","q-fin.RM","q-fin.ST","q-fin.TR"
]

data_qfin = []
for subcat in qfin_subcategories:
    print("Fetching:", subcat)
    search = arxiv.Search(query=f"cat:{subcat}")
    for result in search.results():
        data_qfin.append({
            "title": result.title,
            "authors": [a.name for a in result.authors],
            "subcategory": subcat
        })
    time.sleep(3)

df_qfin = pd.DataFrame(data_qfin)

G_qfin = nx.Graph()
for _, row in df_qfin.iterrows():
    authors = row["authors"]
    for i in range(len(authors)):
        for j in range(i+1, len(authors)):
            G_qfin.add_edge(authors[i], authors[j])

partition_qfin = community_louvain.best_partition(G_qfin)

df_qfin.to_csv("qfin_dataset.csv", index=False)
nx.write_gexf(G_qfin, "qfin_graph.gexf")


# STATISTICS PIPELINE
stat_subcategories = [
    "stat.AP","stat.CO","stat.ML","stat.ME","stat.OT","stat.TH"
]

data_stat = []
for subcat in stat_subcategories:
    print("Fetching:", subcat)
    search = arxiv.Search(query=f"cat:{subcat}")
    for result in search.results():
        data_stat.append({
            "title": result.title,
            "authors": [a.name for a in result.authors],
            "subcategory": subcat
        })
    time.sleep(3)

df_stat = pd.DataFrame(data_stat)

G_stat = nx.Graph()
for _, row in df_stat.iterrows():
    authors = row["authors"]
    for i in range(len(authors)):
        for j in range(i+1, len(authors)):
            G_stat.add_edge(authors[i], authors[j])

partition_stat = community_louvain.best_partition(G_stat)

df_stat.to_csv("stat_dataset.csv", index=False)
nx.write_gexf(G_stat, "stat_graph.gexf")


# EESS PIPELINE
eess_subcategories = [
    "eess.AS","eess.IV","eess.SP","eess.SY"
]

data_eess = []
for subcat in eess_subcategories:
    print("Fetching:", subcat)
    search = arxiv.Search(query=f"cat:{subcat}")
    for result in search.results():
        data_eess.append({
            "title": result.title,
            "authors": [a.name for a in result.authors],
            "subcategory": subcat
        })
    time.sleep(3)

df_eess = pd.DataFrame(data_eess)

G_eess = nx.Graph()
for _, row in df_eess.iterrows():
    authors = row["authors"]
    for i in range(len(authors)):
        for j in range(i+1, len(authors)):
            G_eess.add_edge(authors[i], authors[j])

partition_eess = community_louvain.best_partition(G_eess)

df_eess.to_csv("eess_dataset.csv", index=False)
nx.write_gexf(G_eess, "eess_graph.gexf")


# ECON PIPELINE
econ_subcategories = [
    "econ.EM","econ.GN","econ.TH"
]

data_econ = []
for subcat in econ_subcategories:
    print("Fetching:", subcat)
    search = arxiv.Search(query=f"cat:{subcat}")
    for result in search.results():
        data_econ.append({
            "title": result.title,
            "authors": [a.name for a in result.authors],
            "subcategory": subcat
        })
    time.sleep(3)

df_econ = pd.DataFrame(data_econ)

G_econ = nx.Graph()
for _, row in df_econ.iterrows():
    authors = row["authors"]
    for i in range(len(authors)):
        for j in range(i+1, len(authors)):
            G_econ.add_edge(authors[i], authors[j])

partition_econ = community_louvain.best_partition(G_econ)

df_econ.to_csv("econ_dataset.csv", index=False)
nx.write_gexf(G_econ, "econ_graph.gexf")


# COMBINE ALL DATASETS
df_all = pd.concat([
    df,        # physics
    df_math,
    df_cs,
    df_stat,
    df_qbio,
    df_qfin,
    df_eess,
    df_econ
], ignore_index=True)

print("Total Papers:", len(df_all))

# GLOBAL CO-AUTHOR GRAPH
G_all = nx.Graph()
author_domains = defaultdict(set)
for _, row in df_all.iterrows():
    authors = row["authors"]
    subcat = row["subcategory"]
    domain = subcat.split('.')[0]
    for author in authors:
        author_domains[author].add(domain)
    for i in range(len(authors)):
        for j in range(i+1, len(authors)):
            G_all.add_edge(authors[i], authors[j])

print("Total Authors:", G_all.number_of_nodes())
print("Total Edges:", G_all.number_of_edges())

partition_all = community_louvain.best_partition(G_all)
print("Total Communities:", len(set(partition_all.values())))

multi_authors = [
    a for a, domains in author_domains.items()
    if len(domains) > 1
]
print("Multidisciplinary Authors:", len(multi_authors))

betweenness = nx.betweenness_centrality(G_all)
top_bridges = sorted(betweenness.items(), key=lambda x: x[1], reverse=True)[:20]
