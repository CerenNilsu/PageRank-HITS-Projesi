"""Link Analizi Simülatörü: Streamlit demo arayüzü.

Çalıştırma:
    streamlit run app.py
"""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

from linkanaliz import (
    dead_end_graph,
    example_web,
    hits,
    hub_authority_graph,
    pagerank,
    parse_edge_text,
    random_web,
    spider_trap_graph,
)
from linkanaliz.graph import WebGraph
from linkanaliz.viz import convergence_plot, draw_graph, history_plot, score_bars

st.set_page_config(page_title="Link Analizi Simülatörü", layout="wide")

PRESETS = {
    "Örnek web (6 sayfa)": example_web,
    "Dead end örneği": dead_end_graph,
    "Spider trap örneği": spider_trap_graph,
    "Hub / otorite örneği": hub_authority_graph,
}
DEFAULT_EDGES = """# Her satır bir bağlantı: kaynak -> hedef
A -> B
A -> C
B -> C
C -> A
D -> C
"""


def build_graph() -> WebGraph | None:
    """Kenar çubuğundaki seçimlere göre grafı oluşturur."""
    source = st.sidebar.radio(
        "Graf", [*PRESETS, "Rastgele web", "Kendi grafını yaz"], index=0
    )
    if source in PRESETS:
        return PRESETS[source]()
    if source == "Rastgele web":
        n = st.sidebar.slider("Sayfa sayısı", 5, 40, 12)
        deg = st.sidebar.slider("Ortalama giden bağlantı", 1.0, 6.0, 2.5, 0.5)
        dead = st.sidebar.slider("Dead end oranı", 0.0, 0.5, 0.1, 0.05)
        seed = st.sidebar.number_input("Rastgele tohum", 0, 9999, 42)
        return random_web(n, deg, dead, seed=int(seed))

    text = st.sidebar.text_area("Kenar listesi", DEFAULT_EDGES, height=200)
    try:
        return parse_edge_text(text)
    except ValueError as err:
        st.sidebar.error(str(err))
        return None


def scores_table(graph: WebGraph, **columns: np.ndarray) -> pd.DataFrame:
    df = pd.DataFrame({"Sayfa": graph.labels, **columns,
                       "Gelen bağlantı": graph.in_degree(),
                       "Giden bağlantı": graph.out_degree()})
    first = next(iter(columns))
    df = df.sort_values(first, ascending=False).reset_index(drop=True)
    df.index += 1
    return df


def show(fig: plt.Figure) -> None:
    fig.tight_layout()
    st.pyplot(fig, clear_figure=True)
    plt.close(fig)


def pagerank_tab(graph: WebGraph) -> None:
    c1, c2, c3 = st.columns(3)
    alpha = c1.slider("Sönümleme faktörü α", 0.05, 1.0, 0.85, 0.01,
                      help="Gezginin bağlantı izleme olasılığı. 1 - α: ışınlanma olasılığı.")
    fix_dead = c2.toggle("Dead end düzeltmesi", value=True,
                         help="Kapalıysa dead end'deki olasılık kütlesi kaybolur.")
    max_iter = c3.slider("En fazla iterasyon", 10, 500, 100)

    result = pagerank(graph, alpha=alpha, max_iter=max_iter, tol=1e-10,
                      dangling="uniform" if fix_dead else "ignore")

    m1, m2, m3 = st.columns(3)
    m1.metric("İterasyon", result.iterations)
    m2.metric("Yakınsadı mı?", "Evet" if result.converged else "Hayır")
    m3.metric("Toplam olasılık kütlesi", f"{result.total_mass:.4f}")
    if result.total_mass < 0.99:
        st.warning("Olasılık kütlesi sızıyor: dead end düzeltmesini açın ya da α'yı düşürün.")
    traps = graph.spider_traps()
    if traps and alpha >= 0.999:
        st.warning("Teleportation yok (α = 1): spider trap tüm kütleyi emiyor.")

    left, right = st.columns([1, 1.3])
    with left:
        show(draw_graph(graph, result.scores, title="Düğüm boyutu = PageRank"))
    with right:
        st.dataframe(scores_table(graph, PageRank=result.scores).style.format(
            {"PageRank": "{:.4f}"}), width="stretch")

    left, right = st.columns(2)
    with left:
        if graph.n <= 12:
            fig = history_plot(result.history, graph.labels, show_total=True,
                               title="Skorların iterasyonlara göre değişimi")
        else:  # çok düğümde tek tek çizgiler okunmaz
            fig = _total_mass_plot(result.history)
        show(fig)
    with right:
        show(convergence_plot({f"α = {alpha:.2f}": result.residuals},
                              title="Yakınsama (log ölçek)"))


def _total_mass_plot(history: list[np.ndarray]) -> plt.Figure:
    fig, ax = plt.subplots(figsize=(6, 3.6))
    ax.plot([h.sum() for h in history], color="black")
    ax.set_xlabel("İterasyon")
    ax.set_ylabel("Toplam kütle")
    ax.set_title("Toplam olasılık kütlesi")
    ax.grid(alpha=0.3)
    return fig


def alpha_tab(graph: WebGraph) -> None:
    st.markdown("Aynı graf üzerinde farklı α değerlerinin yakınsama hızına ve skorlara etkisi.")
    alphas = st.multiselect("α değerleri", [0.3, 0.5, 0.7, 0.85, 0.9, 0.95, 0.99],
                            default=[0.5, 0.85, 0.99])
    if not alphas:
        st.info("En az bir α değeri seçin.")
        return
    results = {a: pagerank(graph, alpha=a, max_iter=5000) for a in sorted(alphas)}

    st.dataframe(pd.DataFrame({
        "α": [f"{a:.2f}" for a in results],
        "İterasyon": [r.iterations for r in results.values()],
        "Süre (ms)": [round(r.elapsed_ms, 3) for r in results.values()],
    }), hide_index=True)
    left, right = st.columns(2)
    with left:
        show(convergence_plot({f"α = {a:.2f}": r.residuals for a, r in results.items()},
                              title="Yakınsama hızı"))
    with right:
        show(score_bars(graph.labels, {f"α = {a:.2f}": r.scores for a, r in results.items()},
                        title="PageRank skorları"))


def hits_tab(graph: WebGraph) -> None:
    if graph.num_edges == 0:
        st.info("HITS için grafta en az bir bağlantı olmalı.")
        return
    result = hits(graph)
    st.metric("İterasyon", result.iterations)
    left, right = st.columns([1, 1.3])
    with left:
        kind = st.radio("Düğüm boyutu", ["Authority", "Hub"], horizontal=True)
        scores = result.authorities if kind == "Authority" else result.hubs
        show(draw_graph(graph, scores, title=f"Düğüm boyutu = {kind}"))
    with right:
        st.dataframe(scores_table(graph, Authority=result.authorities, Hub=result.hubs)
                     .style.format({"Authority": "{:.4f}", "Hub": "{:.4f}"}),
                     width="stretch")
        show(score_bars(graph.labels, {"Hub": result.hubs, "Authority": result.authorities},
                        title="Hub ve authority skorları"))


def main() -> None:
    st.title("Link Analizi Simülatörü: PageRank ve HITS")
    st.caption("Akıllı Bilgi Erişim Sistemleri ve Metin Analitiği · Proje 4.3")

    graph = build_graph()
    if graph is None:
        return

    info = graph.summary()
    st.sidebar.markdown("---")
    st.sidebar.markdown(f"**{info['Ad']}**  \n{info['Düğüm sayısı']} sayfa, "
                        f"{info['Kenar sayısı']} bağlantı")
    if info["Dead end düğümleri"]:
        st.sidebar.markdown(f"Dead end: {', '.join(info['Dead end düğümleri'])}")
    if info["Spider trap kümeleri"]:
        traps = ["{" + ", ".join(t) + "}" for t in info["Spider trap kümeleri"]]
        st.sidebar.markdown(f"Spider trap: {', '.join(traps)}")

    tab_pr, tab_alpha, tab_hits = st.tabs(["PageRank", "α karşılaştırması", "HITS"])
    with tab_pr:
        pagerank_tab(graph)
    with tab_alpha:
        alpha_tab(graph)
    with tab_hits:
        hits_tab(graph)


main()
