"""HITS (Hyperlink-Induced Topic Search) algoritması.

Her sayfanın iki skoru vardır:
    * Authority (otorite) a: iyi hub'lar tarafından bağlantı alan sayfa.
    * Hub (merkez) h: iyi otoritelere bağlantı veren sayfa.

Yinelemeli güncellemeler (A: komşuluk matrisi):

    a_{t+1} = Aᵀ h_t        (bana bağlanan hub'ların toplamı)
    h_{t+1} = A  a_{t+1}    (bağlandığım otoritelerin toplamı)

Her adımda vektörler birim L2 normuna getirilir. Yakınsama noktasında
a, AᵀA'nın; h ise AAᵀ'nın baskın özvektörüdür.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field

import numpy as np

from .graph import WebGraph


@dataclass
class HITSResult:
    """HITS hesaplamasının çıktısı."""

    hubs: np.ndarray
    authorities: np.ndarray
    iterations: int
    converged: bool
    residuals: list[float] = field(default_factory=list)
    hub_history: list[np.ndarray] = field(default_factory=list)
    authority_history: list[np.ndarray] = field(default_factory=list)
    elapsed_ms: float = 0.0

    def ranking(self, labels: list[str], kind: str = "authority") -> list[tuple[str, float]]:
        """(etiket, skor) çiftlerini azalan sırada döndürür. kind: 'authority' | 'hub'."""
        if kind not in ("authority", "hub"):
            raise ValueError("kind 'authority' veya 'hub' olmalı.")
        scores = self.authorities if kind == "authority" else self.hubs
        order = np.argsort(-scores, kind="stable")
        return [(labels[i], float(scores[i])) for i in order]


def hits(
    graph: WebGraph,
    tol: float = 1e-10,
    max_iter: int = 1000,
    keep_history: bool = True,
) -> HITSResult:
    """Power Iteration ile HITS hub ve authority skorlarını hesaplar.

    Args:
        graph: Web grafiği.
        tol: Durma ölçütü; hub ve authority vektörlerindeki toplam L1
            değişimi bu değerin altına düşünce durulur.
        max_iter: En fazla iterasyon sayısı.
        keep_history: Her iterasyonun vektörlerini sakla.
    """
    if tol <= 0:
        raise ValueError("tol pozitif olmalı.")
    if max_iter < 1:
        raise ValueError("max_iter en az 1 olmalı.")

    A = graph.adjacency
    n = graph.n
    if graph.num_edges == 0:
        raise ValueError("HITS için grafta en az bir bağlantı olmalı.")

    h = np.full(n, 1.0 / np.sqrt(n))
    a = np.full(n, 1.0 / np.sqrt(n))
    hub_hist = [h.copy()] if keep_history else []
    auth_hist = [a.copy()] if keep_history else []
    residuals: list[float] = []
    converged = False

    start = time.perf_counter()
    for _ in range(max_iter):
        a_next = _unit_norm(A.T @ h)
        h_next = _unit_norm(A @ a_next)

        residual = float(np.abs(a_next - a).sum() + np.abs(h_next - h).sum())
        residuals.append(residual)
        a, h = a_next, h_next
        if keep_history:
            hub_hist.append(h.copy())
            auth_hist.append(a.copy())
        if residual < tol:
            converged = True
            break
    elapsed_ms = (time.perf_counter() - start) * 1000.0

    return HITSResult(
        hubs=h,
        authorities=a,
        iterations=len(residuals),
        converged=converged,
        residuals=residuals,
        hub_history=hub_hist,
        authority_history=auth_hist,
        elapsed_ms=elapsed_ms,
    )


def hits_eigen(graph: WebGraph) -> tuple[np.ndarray, np.ndarray]:
    """Referans çözüm: (hub, authority) = (AAᵀ, AᵀA) baskın özvektörleri."""
    A = graph.adjacency
    hub = _principal_eigvec(A @ A.T)
    auth = _principal_eigvec(A.T @ A)
    return hub, auth


def _principal_eigvec(M: np.ndarray) -> np.ndarray:
    eigvals, eigvecs = np.linalg.eigh(M)  # M simetrik
    v = eigvecs[:, np.argmax(eigvals)]
    v = np.abs(v)  # Perron-Frobenius: baskın özvektör negatif olmayan seçilebilir
    return _unit_norm(v)


def _unit_norm(v: np.ndarray) -> np.ndarray:
    norm = np.linalg.norm(v)
    return v / norm if norm > 0 else v
