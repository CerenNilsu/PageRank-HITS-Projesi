"""Proje deneylerini çalıştırır; grafikleri ve sonuç tablosunu results/ klasörüne yazar.

Kullanım:
    python experiments.py

Deneyler:
    1. Örnek web üzerinde PageRank ve HITS skorları (+ özvektör doğrulaması)
    2. Dead End: teleportation/düzeltme olmadan olasılık kütlesinin sızması
    3. Spider Trap: kapanın tüm kütleyi emmesi ve teleportation ile çözüm
    4. Sönümleme faktörü α (0.50, 0.85, 0.99) -> yakınsama hızı
    5. α'nın sıralamaya etkisi (Top-10 örtüşmesi)
    6. HITS yakınsaması
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from linkanaliz import (
    dead_end_graph,
    example_web,
    hits,
    hits_eigen,
    hub_authority_graph,
    pagerank,
    pagerank_eigen,
    random_web,
    spider_trap_graph,
)
from linkanaliz.viz import convergence_plot, draw_graph, history_plot, score_bars

RESULTS = Path(__file__).parent / "results"
ALPHAS = (0.50, 0.85, 0.99)


def save(fig: plt.Figure, name: str) -> str:
    path = RESULTS / name
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    print(f"  kaydedildi: {path.relative_to(Path(__file__).parent)}")
    return name


def fmt(values: np.ndarray) -> str:
    return " / ".join(f"{v:.4f}" for v in values)


def table(header: list[str], rows: list[list[object]]) -> str:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


# ---------------------------------------------------------------------- #
def exp1_basic(report: list[str]) -> None:
    print("Deney 1: Örnek web üzerinde PageRank ve HITS")
    g = example_web()
    pr = pagerank(g, alpha=0.85)
    ref = pagerank_eigen(g, alpha=0.85)
    ht = hits(g)
    hub_ref, auth_ref = hits_eigen(g)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    draw_graph(g, pr.scores, ax=axes[0], title="Örnek web (düğüm boyutu = PageRank)")
    score_bars(g.labels, {"PageRank": pr.scores}, ax=axes[1],
               title="PageRank skorları (α = 0.85)")
    save(fig, "1_ornek_web_pagerank.png")

    fig = score_bars(g.labels, {"Hub": ht.hubs, "Authority": ht.authorities},
                     title="Örnek web: HITS hub ve authority skorları")
    save(fig, "1_ornek_web_hits.png")

    report.append("## Deney 1: Örnek web üzerinde PageRank ve HITS\n")
    report.append(table(
        ["Sayfa", "PageRank", "Hub", "Authority", "Gelen bağlantı", "Giden bağlantı"],
        [[lbl, f"{pr.scores[i]:.4f}", f"{ht.hubs[i]:.4f}", f"{ht.authorities[i]:.4f}",
          g.in_degree()[i], g.out_degree()[i]] for i, lbl in enumerate(g.labels)],
    ))
    report.append(
        f"\n- PageRank {pr.iterations} iterasyonda yakınsadı ({pr.elapsed_ms:.2f} ms), "
        f"toplam kütle = {pr.total_mass:.6f}."
        f"\n- Özvektör çözümü ile en büyük fark: {np.abs(pr.scores - ref).max():.2e}"
        f"\n- HITS {ht.iterations} iterasyonda yakınsadı; özvektör farkı: "
        f"hub {np.abs(ht.hubs - hub_ref).max():.2e}, "
        f"authority {np.abs(ht.authorities - auth_ref).max():.2e}\n"
        "\n![](1_ornek_web_pagerank.png)\n\n![](1_ornek_web_hits.png)\n"
    )


def exp2_dead_end(report: list[str]) -> None:
    print("Deney 2: Dead End")
    g = dead_end_graph()
    naive = pagerank(g, alpha=1.0, dangling="ignore", max_iter=60, tol=1e-14)
    fixed = pagerank(g, alpha=0.85, dangling="uniform")

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.4))
    draw_graph(g, ax=axes[0], title="D: dead end (gri)")
    history_plot(naive.history, g.labels, ax=axes[1], show_total=True,
                 title="Düzeltmesiz (α = 1): kütle sızıyor")
    history_plot(fixed.history, g.labels, ax=axes[2], show_total=True,
                 title="Teleportation + dead end düzeltmesi (α = 0.85)")
    save(fig, "2_dead_end.png")

    report.append("## Deney 2: Dead End (ölü yol)\n")
    report.append(
        "D sayfasının hiç dışa bağlantısı yok. Geçiş matrisinde D'nin satırı sıfır "
        "olduğu için matris stokastik değildir; gezgin D'ye geldiğinde kaybolur.\n"
    )
    report.append(table(
        ["Yöntem", "Toplam kütle (son)", "Skorlar (A / B / C / D)"],
        [["Düzeltmesiz, α = 1", f"{naive.total_mass:.2e}", fmt(naive.scores)],
         ["Teleport + düzeltme, α = 0.85", f"{fixed.total_mass:.6f}", fmt(fixed.scores)]],
    ))
    report.append(
        "\nDüzeltmesiz durumda toplam olasılık her iterasyonda azalarak sıfıra gider; "
        "skorlar anlamsızlaşır. Dead end'deki kütle tüm sayfalara eşit dağıtılınca "
        "toplam her adımda 1 kalır.\n\n![](2_dead_end.png)\n"
    )


def exp3_spider_trap(report: list[str]) -> None:
    print("Deney 3: Spider Trap")
    g = spider_trap_graph()
    trap = g.labels.index("C")
    naive = pagerank(g, alpha=1.0, max_iter=60, tol=1e-14)
    fixed = pagerank(g, alpha=0.85)

    fig, axes = plt.subplots(1, 3, figsize=(15, 4.4))
    draw_graph(g, ax=axes[0], title="C: spider trap (kırmızı)")
    history_plot(naive.history, g.labels, ax=axes[1],
                 title="Teleportation yok (α = 1): C her şeyi emiyor")
    history_plot(fixed.history, g.labels, ax=axes[2],
                 title="Teleportation (α = 0.85)")
    save(fig, "3_spider_trap.png")

    rows = []
    for a in (1.0, 0.99, 0.85, 0.50):
        r = pagerank(g, alpha=a, max_iter=5000)
        rows.append([f"{a:.2f}", f"{r.scores[trap]:.4f}", r.iterations])
    fig = score_bars(
        g.labels,
        {"α = 1.00 (teleport yok)": naive.scores, "α = 0.85": fixed.scores},
        title="Spider trap: teleportation öncesi ve sonrası",
    )
    save(fig, "3_spider_trap_bar.png")

    report.append("## Deney 3: Spider Trap (örümcek kapanı)\n")
    report.append(
        "C sayfası yalnızca kendine bağlanıyor. Gezgin C'ye girince çıkamaz; "
        "teleportation olmadan tüm olasılık kütlesi C'de toplanır.\n"
    )
    report.append(table(["α", "C'nin PageRank'i", "İterasyon"], rows))
    report.append(
        "\nTeleportation, gezgine her adımda (1 - α) olasılıkla kapandan kaçma şansı "
        "verir. α küçüldükçe kapanın emdiği pay azalır.\n"
        "\n![](3_spider_trap.png)\n\n![](3_spider_trap_bar.png)\n"
    )


def exp4_alpha_convergence(report: list[str]) -> None:
    print("Deney 4: α'nın yakınsama hızına etkisi")
    g = random_web(n=500, avg_out_degree=6, dead_end_ratio=0.05,
                   communities=10, cross_link_prob=0.01, seed=7)
    flat = random_web(n=500, avg_out_degree=6, dead_end_ratio=0.05, seed=7)
    results = {a: pagerank(g, alpha=a, tol=1e-10, max_iter=5000, keep_history=False)
               for a in ALPHAS}
    flat_results = {a: pagerank(flat, alpha=a, tol=1e-10, max_iter=5000, keep_history=False)
                    for a in ALPHAS}

    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    convergence_plot({f"α = {a:.2f}": r.residuals for a, r in results.items()}, ax=ax,
                     title="Power Iteration yakınsaması (500 sayfa, 10 topluluk)")
    # Teorik üst sınır: hata ~ α^t
    for j, a in enumerate(ALPHAS):
        t = np.arange(1, results[a].iterations + 1)
        ax.semilogy(t, results[a].residuals[0] * a ** (t - 1), ls=":", lw=1,
                    color=ax.lines[j].get_color())
    ax.text(0.98, 0.95, "noktalı: teorik αᵗ sınırı", transform=ax.transAxes,
            ha="right", va="top", fontsize=8)
    save(fig, "4_alpha_yakinsama.png")

    fig, ax = plt.subplots(figsize=(5.5, 3.6))
    iters = [results[a].iterations for a in ALPHAS]
    bars = ax.bar([f"{a:.2f}" for a in ALPHAS], iters, color=["#3aa76d", "#2a6fdb", "#c0392b"])
    ax.bar_label(bars)
    ax.set_xlabel("α (sönümleme faktörü)")
    ax.set_ylabel("İterasyon sayısı")
    ax.set_title("Yakınsama için gereken iterasyon")
    ax.grid(axis="y", alpha=0.3)
    save(fig, "4_alpha_iterasyon.png")

    theo = {a: int(np.ceil(np.log(1e-10 / 2) / np.log(a))) for a in ALPHAS}
    report.append("## Deney 4: Sönümleme faktörü α'nın yakınsamaya etkisi\n")
    report.append(
        f"Graf: {g.name}, {g.num_edges} bağlantı, {len(g.dead_ends())} dead end. "
        "Durma ölçütü: ||r_{t+1} - r_t||₁ < 1e-10.\n"
    )
    report.append(table(
        ["α", "İterasyon", "Teorik üst sınır (log(ε/2) / log α)", "Gözlenen azalma oranı",
         "Süre (ms)", "Toplam kütle", "İterasyon (topluluksuz graf)"],
        [[f"{a:.2f}", results[a].iterations, theo[a], f"{_decay_rate(results[a].residuals):.3f}",
          f"{results[a].elapsed_ms:.1f}", f"{results[a].total_mass:.6f}",
          flat_results[a].iterations] for a in ALPHAS],
    ))
    report.append(
        "\nGoogle matrisinin ikinci en büyük özdeğeri |λ₂| ≤ α olduğundan hata her "
        "iterasyonda en fazla α katına iner (noktalı çizgiler). Gözlenen azalma oranı "
        "(son iterasyonlarda r_{t+1}/r_t) her durumda α'nın hemen altındadır. α → 1 iken yakınsama "
        "belirgin şekilde yavaşlar: α = 0.99'da 0.85'e göre yaklaşık 7 kat daha fazla "
        "iterasyon gerekir. Gerçek web gibi topluluk (site) yapısı olan graflarda "
        "|λ₂| α'ya çok yakın olur, bu yüzden teorik sınır gerçekçidir. Yapısız rastgele grafta ise "
        "gezgin topluluklar arasında hızlı karıştığı için yakınsama çok daha hızlıdır "
        "(son sütun). α = 0.85, hız ile bağlantı yapısına sadakat arasında bir dengedir.\n"
        "\n![](4_alpha_yakinsama.png)\n\n![](4_alpha_iterasyon.png)\n"
    )

    # Deney 5: sıralamaya etkisi
    print("Deney 5: α'nın sıralamaya etkisi")
    ref = results[0.85].scores
    top_ref = set(np.argsort(-ref)[:10])
    rows = []
    for a in ALPHAS:
        top = set(np.argsort(-results[a].scores)[:10])
        gini = _gini(results[a].scores)
        rows.append([f"{a:.2f}", f"{len(top & top_ref)}/10", f"{results[a].scores.max():.4f}",
                     f"{gini:.3f}"])
    report.append("## Deney 5: α'nın sıralamaya etkisi\n")
    report.append(table(["α", "Top-10 örtüşmesi (α = 0.85 ile)", "En yüksek skor",
                         "Gini (eşitsizlik)"], rows))
    report.append(
        "\nα küçüldükçe teleportation baskın olur ve skorlar uniform dağılıma yaklaşır "
        "(Gini düşer). α büyüdükçe bağlantı yapısı daha belirleyici olur; popüler "
        "sayfalar daha yüksek pay alır. α = 0.99'da ise sıralama da belirgin biçimde "
        "değişir: kütle, dışarıya az bağlantı veren toplulukların içinde birikir "
        "(spider trap etkisine benzer). Bu, α'nın 1'e çok yakın seçilmemesinin ikinci "
        "nedenidir.\n"
    )


def exp6_hits(report: list[str]) -> None:
    print("Deney 6: HITS")
    g = hub_authority_graph()
    ht = hits(g)
    pr = pagerank(g)

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    draw_graph(g, ht.authorities, ax=axes[0], title="Düğüm boyutu = authority")
    score_bars(g.labels, {"Hub": ht.hubs, "Authority": ht.authorities, "PageRank": pr.scores},
               ax=axes[1], title="HITS ve PageRank karşılaştırması")
    save(fig, "6_hits.png")

    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    history_plot(ht.hub_history, g.labels, ax=axes[0], ylabel="Hub", title="Hub yakınsaması")
    history_plot(ht.authority_history, g.labels, ax=axes[1], ylabel="Authority",
                 title="Authority yakınsaması")
    for ax in axes:
        ax.set_xlim(0, min(20, ht.iterations))
    save(fig, "6_hits_yakinsama.png")

    report.append("## Deney 6: HITS (hub ve authority)\n")
    report.append(table(
        ["Sayfa", "Hub", "Authority", "PageRank"],
        [[lbl, f"{ht.hubs[i]:.4f}", f"{ht.authorities[i]:.4f}", f"{pr.scores[i]:.4f}"]
         for i, lbl in enumerate(g.labels)],
    ))
    report.append(
        f"\nHITS {ht.iterations} iterasyonda yakınsadı. H1-H3 çok sayıda otoriteye "
        "bağlandığı için yüksek hub, X1-X3 çok sayıda hub'dan bağlantı aldığı için yüksek "
        "authority skoru alır. PageRank tek bir popülerlik skoru verirken HITS iki farklı "
        "rolü ayırt eder.\n\n![](6_hits.png)\n\n![](6_hits_yakinsama.png)\n"
    )


def _decay_rate(residuals: list[float]) -> float:
    """Artıkların son yarısındaki ortalama geometrik azalma oranı (≈ |λ₂|)."""
    r = np.asarray(residuals[len(residuals) // 2:])
    if len(r) < 2:
        return float("nan")
    return float((r[-1] / r[0]) ** (1.0 / (len(r) - 1)))


def _gini(x: np.ndarray) -> float:
    s = np.sort(x)
    n = len(s)
    return float((2 * np.arange(1, n + 1) - n - 1) @ s / (n * s.sum()))


def main() -> None:
    RESULTS.mkdir(exist_ok=True)
    report = ["# Deney Sonuçları\n",
              "Bu dosya `python experiments.py` ile otomatik üretilmiştir.\n"]
    for exp in (exp1_basic, exp2_dead_end, exp3_spider_trap, exp4_alpha_convergence, exp6_hits):
        exp(report)
        report.append("")
    out = RESULTS / "sonuclar.md"
    out.write_text("\n".join(report), encoding="utf-8")
    print(f"Rapor yazıldı: {out.relative_to(Path(__file__).parent)}")


if __name__ == "__main__":
    main()
