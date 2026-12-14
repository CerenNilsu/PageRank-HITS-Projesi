"""PageRank algoritması: Markov zinciri, teleportation ve Power Iteration.

Rastgele gezgin (random surfer) modeli:
    * α olasılıkla bulunduğu sayfadaki bağlantılardan birini rastgele izler,
    * (1 - α) olasılıkla herhangi bir sayfaya ışınlanır (teleportation).

Güncelleme kuralı (P: satır-stokastik geçiş matrisi, r: olasılık vektörü):

    r_{t+1} = α · (Pᵀ r_t + (d · r_t) / n · 1) + (1 - α) / n · 1

Burada d, dead end düğümlerini gösteren 0/1 vektörüdür. Dead end'deki
olasılık kütlesi tüm sayfalara eşit dağıtılır; böylece kütle kaybolmaz.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from typing import Literal

import numpy as np

from .graph import WebGraph

DanglingPolicy = Literal["uniform", "ignore"]


@dataclass
class PageRankResult:
    """PageRank hesaplamasının çıktısı.

    Attributes:
        scores: Son PageRank vektörü (toplamı, kütle kaybı yoksa 1'dir).
        iterations: Yapılan iterasyon sayısı.
        converged: Tolerans değerine ulaşıldı mı?
        residuals: Her iterasyondaki L1 farkı ||r_{t+1} - r_t||_1.
        history: Her iterasyondaki skor vektörleri (iterasyon 0 dahil).
        elapsed_ms: Hesaplama süresi (milisaniye).
    """

    scores: np.ndarray
    iterations: int
    converged: bool
    residuals: list[float] = field(default_factory=list)
    history: list[np.ndarray] = field(default_factory=list)
    elapsed_ms: float = 0.0

    @property
    def total_mass(self) -> float:
        """Skorların toplamı. 1'den küçükse olasılık kütlesi sızmıştır."""
        return float(self.scores.sum())

    def ranking(self, labels: list[str]) -> list[tuple[str, float]]:
        """(etiket, skor) çiftlerini skora göre azalan sırada döndürür."""
        order = np.argsort(-self.scores, kind="stable")
        return [(labels[i], float(self.scores[i])) for i in order]


def transition_matrix(graph: WebGraph) -> np.ndarray:
    """Satır-stokastik geçiş (yönlendirme) matrisi P.

    P[i, j] = A[i, j] / outdeg(i). Dead end satırları sıfır kalır.
    """
    adj = graph.adjacency
    row_sums = adj.sum(axis=1, keepdims=True)
    with np.errstate(divide="ignore", invalid="ignore"):
        P = np.where(row_sums > 0, adj / row_sums, 0.0)
    return P


def google_matrix(graph: WebGraph, alpha: float = 0.85) -> np.ndarray:
    """Teleportation ve dead end düzeltmesi içeren Google matrisi G.

    G = α · (P + d·(1/n)·1ᵀ) + (1 - α)/n · 1·1ᵀ   (satır-stokastik)

    Küçük graflarda doğrulama ve gösterim içindir; büyük graflarda
    PageRank seyrek güncelleme ile hesaplanır, G hiç oluşturulmaz.
    """
    _validate_alpha(alpha)
    n = graph.n
    P = transition_matrix(graph)
    dangling = P.sum(axis=1) == 0
    P[dangling] = 1.0 / n
    return alpha * P + (1.0 - alpha) / n


def pagerank(
    graph: WebGraph,
    alpha: float = 0.85,
    tol: float = 1e-10,
    max_iter: int = 1000,
    dangling: DanglingPolicy = "uniform",
    personalization: np.ndarray | None = None,
    keep_history: bool = True,
) -> PageRankResult:
    """Power Iteration ile PageRank hesaplar.

    Args:
        graph: Web grafiği.
        alpha: Sönümleme faktörü (bağlantı izleme olasılığı), 0 < α ≤ 1.
            α = 1 teleportation olmadan saf rastgele gezgindir.
        tol: Durma ölçütü; ||r_{t+1} - r_t||_1 < tol olduğunda durulur.
        max_iter: En fazla iterasyon sayısı.
        dangling: Dead end politikası.
            "uniform": dead end kütlesi tüm sayfalara eşit dağıtılır (doğru yöntem).
            "ignore":  kütle kaybolur (sorunu göstermek için).
        personalization: Teleportation dağılımı (varsayılan: uniform).
        keep_history: Her iterasyonun skor vektörünü sakla.

    Returns:
        PageRankResult
    """
    _validate_alpha(alpha)
    if tol <= 0:
        raise ValueError("tol pozitif olmalı.")
    if max_iter < 1:
        raise ValueError("max_iter en az 1 olmalı.")
    if dangling not in ("uniform", "ignore"):
        raise ValueError("dangling 'uniform' veya 'ignore' olmalı.")

    n = graph.n
    teleport = _teleport_vector(n, personalization)
    P = transition_matrix(graph)
    PT = P.T.copy()  # sütun yönlü çarpım için önceden transpoze et
    is_dangling = P.sum(axis=1) == 0

    r = np.full(n, 1.0 / n)
    history = [r.copy()] if keep_history else []
    residuals: list[float] = []
    converged = False

    start = time.perf_counter()
    for _ in range(max_iter):
        link_part = PT @ r
        if dangling == "uniform":
            link_part += r[is_dangling].sum() * teleport
        r_next = alpha * link_part + (1.0 - alpha) * teleport

        residual = float(np.abs(r_next - r).sum())
        residuals.append(residual)
        r = r_next
        if keep_history:
            history.append(r.copy())
        if residual < tol:
            converged = True
            break
    elapsed_ms = (time.perf_counter() - start) * 1000.0

    return PageRankResult(
        scores=r,
        iterations=len(residuals),
        converged=converged,
        residuals=residuals,
        history=history,
        elapsed_ms=elapsed_ms,
    )


def pagerank_eigen(graph: WebGraph, alpha: float = 0.85) -> np.ndarray:
    """PageRank'i Google matrisinin baskın sol özvektörü olarak hesaplar.

    Power Iteration sonucunu doğrulamak için referans çözümdür (O(n³)).
    """
    G = google_matrix(graph, alpha)
    eigvals, eigvecs = np.linalg.eig(G.T)
    principal = eigvecs[:, np.argmax(eigvals.real)].real
    return principal / principal.sum()


def _validate_alpha(alpha: float) -> None:
    if not 0.0 < alpha <= 1.0:
        raise ValueError(f"alpha (0, 1] aralığında olmalı, gelen: {alpha}")


def _teleport_vector(n: int, personalization: np.ndarray | None) -> np.ndarray:
    if personalization is None:
        return np.full(n, 1.0 / n)
    v = np.asarray(personalization, dtype=float)
    if v.shape != (n,):
        raise ValueError(f"personalization uzunluğu {n} olmalı.")
    if np.any(v < 0) or v.sum() == 0:
        raise ValueError("personalization negatif olmayan ve toplamı > 0 olmalı.")
    return v / v.sum()
