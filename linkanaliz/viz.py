"""Görselleştirme: graf çizimi, skor çubuk grafikleri ve yakınsama eğrileri.

Hem deney betiği hem de Streamlit arayüzü bu fonksiyonları kullanır.
"""

from __future__ import annotations

from typing import Sequence

import matplotlib

matplotlib.use("Agg")  # ekransız ortamlarda da çalışsın
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import FancyArrowPatch

from .graph import WebGraph

PALETTE = ["#2a6fdb", "#e8833a", "#3aa76d", "#c0392b", "#8e5cc4", "#7f8c8d"]
TRAP_COLOR = "#c0392b"
DEAD_COLOR = "#7f8c8d"
NODE_COLOR = "#2a6fdb"


def circular_layout(n: int) -> np.ndarray:
    """Düğümleri bir çember üzerine eşit aralıklarla yerleştirir."""
    angles = np.pi / 2 - 2 * np.pi * np.arange(n) / n
    return np.column_stack([np.cos(angles), np.sin(angles)])


def draw_graph(
    graph: WebGraph,
    scores: np.ndarray | None = None,
    ax: Axes | None = None,
    title: str | None = None,
) -> Figure:
    """Grafı çizer. Düğüm boyutu skorla orantılıdır.

    Dead end düğümleri gri, spider trap düğümleri kırmızı gösterilir.
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=(5, 5))
    else:
        fig = ax.figure

    n = graph.n
    pos = circular_layout(n)
    if scores is None:
        sizes = np.full(n, 900.0)
    else:
        s = np.asarray(scores, dtype=float)
        s = s / s.max() if s.max() > 0 else np.ones(n)
        sizes = 350 + 1900 * s

    dead = set(graph.dead_ends())
    trap = {i for comp in graph.spider_traps() for i in comp}
    colors = [
        TRAP_COLOR if i in trap else DEAD_COLOR if i in dead else NODE_COLOR
        for i in range(n)
    ]
    radii = np.sqrt(sizes) / 2  # nokta cinsinden yarıçap (ok kırpma için)

    for src, dst in graph.edges():
        if src == dst:
            _draw_self_loop(ax, pos[src], colors[src])
            continue
        mutual = graph.adjacency[dst, src] > 0
        arrow = FancyArrowPatch(
            pos[src],
            pos[dst],
            arrowstyle="-|>",
            mutation_scale=14,
            color="#555555",
            lw=1.2,
            shrinkA=radii[src],
            shrinkB=radii[dst],
            connectionstyle="arc3,rad=0.15" if mutual else "arc3,rad=0.0",
            zorder=1,
        )
        ax.add_patch(arrow)

    ax.scatter(pos[:, 0], pos[:, 1], s=sizes, c=colors, zorder=2, edgecolors="white", linewidths=2)
    for i, label in enumerate(graph.labels):
        ax.text(pos[i, 0], pos[i, 1], label, ha="center", va="center",
                color="white", fontsize=10, fontweight="bold", zorder=3)

    ax.set_xlim(-1.45, 1.45)
    ax.set_ylim(-1.45, 1.45)
    ax.set_aspect("equal")
    ax.axis("off")
    if title:
        ax.set_title(title, fontsize=11)
    return fig


def _draw_self_loop(ax: Axes, center: np.ndarray, color: str) -> None:
    direction = center / (np.linalg.norm(center) or 1.0)
    loop_center = center + direction * 0.22
    ax.add_patch(plt.Circle(loop_center, 0.12, fill=False, color=color, lw=1.4, zorder=1))


def score_bars(
    labels: Sequence[str],
    series: dict[str, np.ndarray],
    ax: Axes | None = None,
    title: str | None = None,
    ylabel: str = "Skor",
) -> Figure:
    """Bir veya birden fazla skor serisini gruplu çubuk grafikle gösterir."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(6, 3.6))
    else:
        fig = ax.figure

    x = np.arange(len(labels))
    k = len(series)
    width = 0.8 / k
    for j, (name, values) in enumerate(series.items()):
        ax.bar(x + (j - (k - 1) / 2) * width, values, width, label=name,
               color=PALETTE[j % len(PALETTE)])
    ax.set_xticks(x, labels)
    ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title, fontsize=11)
    if k > 1:
        ax.legend(fontsize=8)
    ax.grid(axis="y", alpha=0.3)
    ax.set_axisbelow(True)
    return fig


def convergence_plot(
    curves: dict[str, Sequence[float]],
    ax: Axes | None = None,
    title: str | None = None,
    ylabel: str = r"$\|r_{t+1} - r_t\|_1$",
) -> Figure:
    """İterasyona göre artık (residual) değerlerini logaritmik ölçekte çizer."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(6, 3.6))
    else:
        fig = ax.figure

    for j, (name, values) in enumerate(curves.items()):
        vals = np.maximum(np.asarray(values, dtype=float), 1e-17)
        ax.semilogy(np.arange(1, len(vals) + 1), vals, label=name,
                    color=PALETTE[j % len(PALETTE)], lw=1.8)
    ax.set_xlabel("İterasyon")
    ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title, fontsize=11)
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3, which="both")
    return fig


def history_plot(
    history: Sequence[np.ndarray],
    labels: Sequence[str],
    ax: Axes | None = None,
    title: str | None = None,
    ylabel: str = "PageRank",
    show_total: bool = False,
) -> Figure:
    """Her düğümün skorunun iterasyonlar boyunca değişimini çizer."""
    if ax is None:
        fig, ax = plt.subplots(figsize=(6, 3.6))
    else:
        fig = ax.figure

    H = np.vstack(history)
    for i, label in enumerate(labels):
        # Kesikli çizgi: aynı skora sahip düğümlerin üst üste binmesini görünür kılar
        ax.plot(H[:, i], label=label, color=PALETTE[i % len(PALETTE)], lw=1.8,
                ls="-" if i % 2 == 0 else "--")
    if show_total:
        ax.plot(H.sum(axis=1), label="Toplam kütle", color="black", lw=1.4, ls="--")
    ax.set_xlabel("İterasyon")
    ax.set_ylabel(ylabel)
    if title:
        ax.set_title(title, fontsize=11)
    ax.legend(fontsize=8, ncol=2)
    ax.grid(alpha=0.3)
    return fig
