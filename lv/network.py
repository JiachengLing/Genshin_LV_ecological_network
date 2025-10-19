from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import networkx as nx


def plot_alpha_network(
    tids,
    alpha: np.ndarray,
    out_png: Path,
    abs_threshold: float = 0.0,
    rad_neg: float = 0.15,   # curvature for negative edges
    width_scale: float = 3.0,
):
    n = len(tids)
    G = nx.DiGraph()

    # add nodes
    for tid in tids:
        G.add_node(tid)

    # add edges
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            w = alpha[i, j]
            if abs(w) <= abs_threshold:
                continue
            G.add_edge(
                tids[i],
                tids[j],
                weight=w,
                sign="pos" if w > 0 else "neg",
                width=abs(w),
            )

    if G.number_of_edges() == 0:
        print("[!] No edges above threshold, graph skipped.")
        return

    # layout once
    pos = nx.spring_layout(G, seed=42)
    max_w = max(abs(alpha.flatten()))

    plt.figure(figsize=(7, 7))

    # 1) draw negative edges (curved red)
    neg_edges = [(u, v) for u, v, d in G.edges(data=True) if d["sign"] == "neg"]
    if neg_edges:
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=neg_edges,
            edge_color="red",
            width=[width_scale * G[u][v]["width"] / max_w for u, v in neg_edges],
            arrows=True,
            arrowstyle="->",
            arrowsize=12,
            connectionstyle=f"arc3,rad={rad_neg}",
        )

    # 2) draw positive edges (straight green)
    pos_edges = [(u, v) for u, v, d in G.edges(data=True) if d["sign"] == "pos"]
    if pos_edges:
        nx.draw_networkx_edges(
            G,
            pos,
            edgelist=pos_edges,
            edge_color="green",
            width=[width_scale * G[u][v]["width"] / max_w for u, v in pos_edges],
            arrows=True,
            arrowstyle="->",
            arrowsize=12,
            connectionstyle="arc3,rad=0.0",
        )

    # nodes & labels
    nx.draw_networkx_nodes(G, pos, node_color="#e0e0e0", node_size=1500)
    nx.draw_networkx_labels(G, pos, font_size=10, font_weight="bold")

    plt.title("Interaction network (α)")
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(out_png, dpi=300)
    plt.close()
    print(f"[+] Network graph saved as {out_png}")
