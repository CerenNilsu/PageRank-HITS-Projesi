"""Web bağlantı grafiği (Web Graph) veri yapısı ve örnek graf üreticileri.

Graf, yönlü bir komşuluk matrisi (adjacency matrix) ile temsil edilir:
    A[i, j] = 1  ->  i sayfasından j sayfasına bir bağlantı (link) vardır.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Sequence

import numpy as np


@dataclass
class WebGraph:
    """Yönlü web grafiği.

    Attributes:
        adjacency: n x n boyutlu, negatif olmayan komşuluk matrisi.
        labels: Düğüm (sayfa) adları. Verilmezse "P0", "P1", ... kullanılır.
        name: Grafiğin açıklayıcı adı (raporlarda ve arayüzde gösterilir).
    """

    adjacency: np.ndarray
    labels: list[str] = field(default_factory=list)
    name: str = "Web Grafiği"

    def __post_init__(self) -> None:
        adj = np.asarray(self.adjacency, dtype=float)
        if adj.ndim != 2 or adj.shape[0] != adj.shape[1]:
            raise ValueError(f"Komşuluk matrisi kare olmalı, gelen boyut: {adj.shape}")
        if adj.shape[0] == 0:
            raise ValueError("Graf en az bir düğüm içermeli.")
        if np.any(adj < 0):
            raise ValueError("Komşuluk matrisi negatif değer içeremez.")
        self.adjacency = adj

        if not self.labels:
            self.labels = [f"P{i}" for i in range(self.n)]
        if len(self.labels) != self.n:
            raise ValueError(
                f"Etiket sayısı ({len(self.labels)}) düğüm sayısına ({self.n}) eşit olmalı."
            )

    # ------------------------------------------------------------------ #
    # Temel özellikler
    # ------------------------------------------------------------------ #
    @property
    def n(self) -> int:
        """Düğüm (sayfa) sayısı."""
        return self.adjacency.shape[0]

    @property
    def num_edges(self) -> int:
        """Bağlantı (kenar) sayısı."""
        return int(np.count_nonzero(self.adjacency))

    def out_degree(self) -> np.ndarray:
        """Her düğümün dışa giden bağlantı sayısı."""
        return np.count_nonzero(self.adjacency, axis=1)

    def in_degree(self) -> np.ndarray:
        """Her düğüme gelen bağlantı sayısı."""
        return np.count_nonzero(self.adjacency, axis=0)

    def dead_ends(self) -> list[int]:
        """Hiç dışa bağlantısı olmayan düğümler (Dead End / ölü yol)."""
        return [int(i) for i in np.flatnonzero(self.out_degree() == 0)]

    def spider_traps(self) -> list[list[int]]:
        """Spider trap (örümcek kapanı) oluşturan düğüm kümeleri.

        Bir küme; dışarıya hiç bağlantı vermeyen ve kendi içinde döngü
        barındıran güçlü bağlı bileşendir. Rastgele gezgin bu kümeye
        girdiğinde bir daha çıkamaz.

        Kapalı bileşenin dışında yalnızca hiç bağlantı almayan "kaynak"
        sayfalar varsa (gezgin onları en fazla bir kez ziyaret eder), bu
        bileşen grafın asıl gövdesidir ve kapan sayılmaz. Bu nedenle kapan,
        ancak dışarıda kalan başka bir döngü ya da ikinci bir kapalı bileşen
        varsa raporlanır.
        """
        closed, other_cyclic = [], 0
        for comp in self._strongly_connected_components():
            comp_set = set(comp)
            has_cycle = any(self.adjacency[i, j] > 0 for i in comp for j in comp)
            leaves = any(
                j not in comp_set
                for i in comp
                for j in np.flatnonzero(self.adjacency[i])
            )
            if has_cycle and not leaves:
                closed.append(sorted(comp))
            elif has_cycle:
                other_cyclic += 1
        if len(closed) > 1 or (closed and other_cyclic > 0):
            return closed
        return []

    def edges(self) -> list[tuple[int, int]]:
        """Kenar listesi [(kaynak, hedef), ...]."""
        rows, cols = np.nonzero(self.adjacency)
        return list(zip(rows.tolist(), cols.tolist()))

    def summary(self) -> dict[str, object]:
        """Graf hakkında kısa istatistikler."""
        return {
            "Ad": self.name,
            "Düğüm sayısı": self.n,
            "Kenar sayısı": self.num_edges,
            "Dead end düğümleri": [self.labels[i] for i in self.dead_ends()],
            "Spider trap kümeleri": [
                [self.labels[i] for i in trap] for trap in self.spider_traps()
            ],
        }

    # ------------------------------------------------------------------ #
    # Yardımcılar
    # ------------------------------------------------------------------ #
    def _strongly_connected_components(self) -> list[list[int]]:
        """Tarjan algoritması ile güçlü bağlı bileşenler (iteratif sürüm)."""
        n = self.n
        neighbors = [np.flatnonzero(self.adjacency[i]).tolist() for i in range(n)]
        index = [-1] * n
        low = [0] * n
        on_stack = [False] * n
        stack: list[int] = []
        components: list[list[int]] = []
        counter = 0

        for start in range(n):
            if index[start] != -1:
                continue
            work = [(start, 0)]
            while work:
                v, child_i = work.pop()
                if child_i == 0:
                    index[v] = low[v] = counter
                    counter += 1
                    stack.append(v)
                    on_stack[v] = True
                recursed = False
                for k in range(child_i, len(neighbors[v])):
                    w = neighbors[v][k]
                    if index[w] == -1:
                        work.append((v, k + 1))
                        work.append((w, 0))
                        recursed = True
                        break
                    if on_stack[w]:
                        low[v] = min(low[v], index[w])
                if recursed:
                    continue
                if low[v] == index[v]:
                    comp = []
                    while True:
                        w = stack.pop()
                        on_stack[w] = False
                        comp.append(w)
                        if w == v:
                            break
                    components.append(comp)
                if work:
                    parent = work[-1][0]
                    low[parent] = min(low[parent], low[v])
        return components


# ---------------------------------------------------------------------- #
# Graf üreticileri
# ---------------------------------------------------------------------- #
def from_edges(
    edges: Iterable[tuple[str, str]],
    labels: Sequence[str] | None = None,
    name: str = "Özel Graf",
) -> WebGraph:
    """Etiketli kenar listesinden graf oluşturur.

    Örnek: from_edges([("A", "B"), ("B", "C")])
    """
    edges = list(edges)
    if labels is None:
        seen: dict[str, None] = {}
        for src, dst in edges:
            seen.setdefault(src, None)
            seen.setdefault(dst, None)
        labels = list(seen)
    labels = list(labels)
    pos = {label: i for i, label in enumerate(labels)}

    adj = np.zeros((len(labels), len(labels)))
    for src, dst in edges:
        if src not in pos or dst not in pos:
            raise ValueError(f"Bilinmeyen düğüm içeren kenar: {src} -> {dst}")
        adj[pos[src], pos[dst]] = 1.0
    return WebGraph(adj, labels, name)


def parse_edge_text(text: str, name: str = "Özel Graf") -> WebGraph:
    """'A B' veya 'A -> B' biçimindeki satırlardan graf oluşturur.

    Tek başına yazılan bir düğüm adı (ör. 'D'), bağlantısız bir düğüm ekler.
    '#' ile başlayan satırlar yorum kabul edilir.
    """
    edges: list[tuple[str, str]] = []
    labels: dict[str, None] = {}
    for line_no, raw in enumerate(text.splitlines(), start=1):
        line = raw.split("#", 1)[0].replace("->", " ").replace(",", " ").strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) == 1:
            labels.setdefault(parts[0], None)
        elif len(parts) == 2:
            labels.setdefault(parts[0], None)
            labels.setdefault(parts[1], None)
            edges.append((parts[0], parts[1]))
        else:
            raise ValueError(f"{line_no}. satır anlaşılamadı: '{raw}'")
    if not labels:
        raise ValueError("Kenar listesi boş.")
    return from_edges(edges, list(labels), name)


def example_web() -> WebGraph:
    """Sorunsuz (dead end ve spider trap içermeyen) 6 sayfalık örnek web."""
    edges = [
        ("A", "B"), ("A", "C"),
        ("B", "C"), ("B", "D"),
        ("C", "A"), ("C", "D"), ("C", "E"),
        ("D", "E"),
        ("E", "A"), ("E", "F"),
        ("F", "C"),
    ]
    return from_edges(edges, list("ABCDEF"), "Örnek Web (6 sayfa)")


def dead_end_graph() -> WebGraph:
    """D sayfasının hiç dışa bağlantısı olmadığı (dead end) graf."""
    edges = [
        ("A", "B"), ("A", "C"), ("A", "D"),
        ("B", "A"), ("B", "D"),
        ("C", "A"),
        # D -> (hiçbir yere bağlantı yok)
    ]
    return from_edges(edges, list("ABCD"), "Dead End Grafiği (D ölü yol)")


def spider_trap_graph() -> WebGraph:
    """C sayfasının yalnızca kendine bağlandığı (spider trap) graf."""
    edges = [
        ("A", "B"), ("A", "C"), ("A", "D"),
        ("B", "A"), ("B", "D"),
        ("C", "C"),  # C yalnızca kendine bağlanıyor -> örümcek kapanı
        ("D", "B"), ("D", "C"),
    ]
    return from_edges(edges, list("ABCD"), "Spider Trap Grafiği (C kapan)")


def hub_authority_graph() -> WebGraph:
    """HITS için belirgin hub ve otorite sayfaları içeren graf.

    H1-H3 'liste/portal' sayfalarıdır (iyi hub), X1-X3 ise çok bağlantı
    alan 'kaynak' sayfalarıdır (iyi otorite).
    """
    edges = [
        ("H1", "X1"), ("H1", "X2"), ("H1", "X3"),
        ("H2", "X1"), ("H2", "X2"),
        ("H3", "X1"), ("H3", "X3"),
        ("X1", "H2"),
        ("X2", "X3"),
        ("X3", "H1"),
        ("Y", "X1"),
    ]
    labels = ["H1", "H2", "H3", "X1", "X2", "X3", "Y"]
    return from_edges(edges, labels, "Hub-Otorite Grafiği")


def random_web(
    n: int = 200,
    avg_out_degree: float = 5.0,
    dead_end_ratio: float = 0.0,
    communities: int = 1,
    cross_link_prob: float = 0.02,
    seed: int | None = 42,
) -> WebGraph:
    """Popülerliğe dayalı, isteğe bağlı topluluk yapılı rastgele web grafiği.

    Gerçek web'deki gibi bazı sayfalar çok daha fazla bağlantı alır: hedef
    sayfalar, Zipf benzeri bir popülerlik dağılımına göre seçilir. Ayrıca
    sayfalar konu topluluklarına (ör. siteler) bölünebilir; bağlantıların
    çoğu topluluk içinde kalır, yalnızca küçük bir kısmı dışarı çıkar.

    Args:
        n: Düğüm sayısı.
        avg_out_degree: Ortalama dışa bağlantı sayısı.
        dead_end_ratio: Dışa bağlantısı olmayan sayfaların oranı (0-1).
        communities: Topluluk (site) sayısı. 1 ise yapı yoktur.
        cross_link_prob: Bir bağlantının başka bir topluluğa gitme olasılığı.
        seed: Tekrarlanabilirlik için rastgele tohum.
    """
    if n < 2:
        raise ValueError("Rastgele graf için en az 2 düğüm gerekir.")
    if not 0.0 <= dead_end_ratio < 1.0:
        raise ValueError("dead_end_ratio 0 ile 1 arasında olmalı.")
    if not 1 <= communities <= n:
        raise ValueError("communities 1 ile n arasında olmalı.")
    if not 0.0 <= cross_link_prob <= 1.0:
        raise ValueError("cross_link_prob 0 ile 1 arasında olmalı.")

    rng = np.random.default_rng(seed)
    popularity = 1.0 / np.arange(1, n + 1) ** 0.9
    rng.shuffle(popularity)
    group = np.arange(n) % communities

    adj = np.zeros((n, n))
    num_dead = int(round(n * dead_end_ratio))
    dead = set(rng.choice(n, size=num_dead, replace=False).tolist()) if num_dead else set()

    for i in range(n):
        if i in dead:
            continue
        k = max(1, min(n - 1, rng.poisson(avg_out_degree)))
        for _ in range(k):
            same = communities == 1 or rng.random() >= cross_link_prob
            mask = (group == group[i]) if same else (group != group[i])
            probs = np.where(mask, popularity, 0.0)
            probs[i] = 0.0  # kendine bağlantı yok
            probs[adj[i] > 0] = 0.0  # aynı bağlantıyı iki kez ekleme
            if probs.sum() == 0:
                continue
            adj[i, rng.choice(n, p=probs / probs.sum())] = 1.0

    name = f"Rastgele Web ({n} sayfa"
    name += f", {communities} topluluk)" if communities > 1 else ")"
    return WebGraph(adj, name=name)
