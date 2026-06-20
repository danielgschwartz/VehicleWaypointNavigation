import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation, FFMpegWriter
from matplotlib.patches import FancyArrowPatch

def _circle_layout(nodes):
    nodes = sorted(nodes)
    n = len(nodes)
    pos = {}
    for i, node in enumerate(nodes):
        ang = 2 * np.pi * i / max(n, 1)
        pos[node] = np.array([np.cos(ang), np.sin(ang)])
    return pos

def visualize_static(graph, possibilities, best_path, start_node, end_node,
                     out_png="final_path.png", pos_override=None):

    nodes = set(graph.keys())
    for u, nbrs in graph.items():
        nodes.update(nbrs)
    nodes = sorted(nodes)

    if pos_override is not None:
        pos = pos_override
    else:
        pos = _circle_layout(nodes)

    pos = {k: np.array(v, dtype=float) for k, v in pos.items()}

    edges = [(u, v) for u, nbrs in graph.items() for v in nbrs]

    fig, ax = plt.subplots(figsize=(8, 8))
    ax.set_aspect("equal")
    ax.axis("off")

    # Draw edges
    for (u, v) in edges:
        p1, p2 = pos[u], pos[v]
        d = p2 - p1
        L = np.linalg.norm(d) + 1e-9
        p1s = p1 + 0.12 * d / L
        p2s = p2 - 0.12 * d / L

        color = "0.7"
        lw = 1.2

        if best_path:
            for i in range(len(best_path) - 1):
                if (best_path[i], best_path[i+1]) == (u, v):
                    color = "tab:green"
                    lw = 4

        arrow = FancyArrowPatch(
            p1s, p2s,
            arrowstyle="-|>",
            mutation_scale=14,
            linewidth=lw,
            color=color
        )
        ax.add_patch(arrow)

        if (u, v) in possibilities:
            mid = (pos[u] + pos[v]) / 2
            ax.text(mid[0], mid[1],
                    f"{possibilities[(u, v)]:.2f}",
                    fontsize=8,
                    ha="center", va="center")

    # Draw nodes
    xy = np.array([pos[n] for n in nodes])

    colors = []
    for n in nodes:
        if n == start_node:
            colors.append("tab:purple")
        elif n == end_node:
            colors.append("tab:red")
        elif best_path and n in best_path:
            colors.append("tab:green")
        else:
            colors.append("0.85")

    ax.scatter(xy[:, 0], xy[:, 1], s=900, c=colors, zorder=3)

    for n in nodes:
        ax.text(pos[n][0], pos[n][1], n,
                ha="center", va="center", fontsize=10, zorder=4)

    plt.savefig(out_png, bbox_inches="tight", dpi=300)
    plt.close(fig)
    print(f"Saved: {out_png}")

