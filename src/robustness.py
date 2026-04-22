import networkx as nx
import matplotlib.pyplot as plt

def robustness_curve(G, subject):

    sizes = []

    nodes = sorted(G.degree, key=lambda x: x[1], reverse=True)

    for i in range(0, 100, 5):

        remove = [n for n, _ in nodes[:i]]
        G_temp = G.copy()
        G_temp.remove_nodes_from(remove)

        largest = len(max(nx.connected_components(G_temp), key=len))
        sizes.append(largest)

    plt.figure()
    plt.plot(sizes)
    plt.title(f"{subject} Robustness")
    plt.savefig(f"results/{subject}_robustness.png")
    plt.close()