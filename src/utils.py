import networkx as nx
import pandas as pd

BASE_PATH = "data"

def load_graph(subject):
    return nx.read_gexf(f"{BASE_PATH}/{subject}_graph.gexf")

def load_communities(subject):
    df = pd.read_csv(f"{BASE_PATH}/{subject}_communities.csv")
    return dict(zip(df["author"], df["community"]))