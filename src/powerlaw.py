import matplotlib.pyplot as plt

def plot_powerlaw(G, subject):

    degrees = [d for _, d in G.degree()]

    plt.figure()
    plt.hist(degrees, bins=100, log=True)
    plt.title(f"{subject} Degree Distribution (Log)")
    plt.savefig(f"results/{subject}_powerlaw.png")
    plt.close()