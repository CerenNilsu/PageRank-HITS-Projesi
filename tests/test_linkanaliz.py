"""PageRank, HITS ve graf modülleri için birim testleri.

Çalıştırma:  python -m pytest
"""

import numpy as np
import pytest

from linkanaliz import (
    WebGraph,
    dead_end_graph,
    example_web,
    from_edges,
    google_matrix,
    hits,
    hits_eigen,
    hub_authority_graph,
    pagerank,
    pagerank_eigen,
    parse_edge_text,
    random_web,
    spider_trap_graph,
    transition_matrix,
)

ALL_PRESETS = [example_web, dead_end_graph, spider_trap_graph, hub_authority_graph]


# ---------------------------------------------------------------- graf
def test_dead_end_and_spider_trap_detection():
    assert dead_end_graph().dead_ends() == [3]
    assert spider_trap_graph().spider_traps() == [[2]]
    assert example_web().dead_ends() == []
    assert example_web().spider_traps() == []
    # Yalnızca bağlantı almayan kaynak sayfalar kapan oluşturmaz
    assert hub_authority_graph().spider_traps() == []


def test_parse_edge_text():
    g = parse_edge_text("# yorum\nA -> B\nB C\nD\n")
    assert g.labels == ["A", "B", "C", "D"]
    assert g.edges() == [(0, 1), (1, 2)]
    assert g.dead_ends() == [2, 3]


@pytest.mark.parametrize("bad", ["", "A B C"])
def test_parse_edge_text_errors(bad):
    with pytest.raises(ValueError):
        parse_edge_text(bad)


def test_graph_validation():
    with pytest.raises(ValueError):
        WebGraph(np.zeros((2, 3)))
    with pytest.raises(ValueError):
        WebGraph(np.array([[0, -1], [1, 0]]))
    with pytest.raises(ValueError):
        WebGraph(np.zeros((2, 2)), labels=["tek"])
    with pytest.raises(ValueError):
        from_edges([("A", "X")], labels=["A"])


def test_random_web_is_reproducible():
    a = random_web(50, 4, 0.1, communities=3, seed=1)
    b = random_web(50, 4, 0.1, communities=3, seed=1)
    assert np.array_equal(a.adjacency, b.adjacency)
    assert len(a.dead_ends()) == 5
    assert np.all(np.diag(a.adjacency) == 0)


# ------------------------------------------------------------ pagerank
def test_transition_matrix_is_row_stochastic_except_dead_ends():
    g = dead_end_graph()
    sums = transition_matrix(g).sum(axis=1)
    assert np.allclose(sums, [1, 1, 1, 0])
    assert np.allclose(google_matrix(g).sum(axis=1), 1)


@pytest.mark.parametrize("make", ALL_PRESETS)
@pytest.mark.parametrize("alpha", [0.5, 0.85, 0.99])
def test_power_iteration_matches_eigenvector(make, alpha):
    g = make()
    result = pagerank(g, alpha=alpha, tol=1e-13, max_iter=10_000)
    assert result.converged
    assert result.total_mass == pytest.approx(1.0)
    assert np.allclose(result.scores, pagerank_eigen(g, alpha), atol=1e-9)


def test_dead_end_leaks_mass_without_fix():
    leaky = pagerank(dead_end_graph(), alpha=1.0, dangling="ignore", max_iter=80)
    assert leaky.total_mass < 1e-6
    fixed = pagerank(dead_end_graph(), alpha=0.85)
    assert fixed.total_mass == pytest.approx(1.0)


def test_spider_trap_absorbs_all_mass_without_teleport():
    g = spider_trap_graph()
    trapped = pagerank(g, alpha=1.0, max_iter=500)
    assert trapped.scores[2] == pytest.approx(1.0, abs=1e-8)
    escaped = pagerank(g, alpha=0.85)
    assert escaped.scores[2] < 0.75


def test_higher_alpha_converges_slower():
    g = random_web(300, 5, 0.05, communities=8, cross_link_prob=0.01, seed=3)
    iters = [pagerank(g, alpha=a, keep_history=False).iterations for a in (0.5, 0.85, 0.99)]
    assert iters[0] < iters[1] < iters[2]


def test_personalization_biases_scores():
    g = example_web()
    bias = np.zeros(g.n)
    bias[5] = 1.0  # F'ye ışınlan
    assert pagerank(g, personalization=bias).scores[5] > pagerank(g).scores[5]


@pytest.mark.parametrize("kwargs", [{"alpha": 0}, {"alpha": 1.5}, {"tol": 0},
                                    {"max_iter": 0}, {"dangling": "x"}])
def test_pagerank_rejects_bad_arguments(kwargs):
    with pytest.raises(ValueError):
        pagerank(example_web(), **kwargs)


# ---------------------------------------------------------------- hits
@pytest.mark.parametrize("make", [example_web, hub_authority_graph])
def test_hits_matches_eigenvectors(make):
    g = make()
    result = hits(g, tol=1e-13)
    hub_ref, auth_ref = hits_eigen(g)
    assert result.converged
    assert np.linalg.norm(result.hubs) == pytest.approx(1.0)
    assert np.linalg.norm(result.authorities) == pytest.approx(1.0)
    assert np.allclose(result.hubs, hub_ref, atol=1e-8)
    assert np.allclose(result.authorities, auth_ref, atol=1e-8)


def test_hits_identifies_hubs_and_authorities():
    g = hub_authority_graph()
    r = hits(g)
    top_hub = r.ranking(g.labels, "hub")[0][0]
    top_auth = r.ranking(g.labels, "authority")[0][0]
    assert top_hub == "H1"
    assert top_auth == "X1"


def test_hits_requires_edges():
    with pytest.raises(ValueError):
        hits(WebGraph(np.zeros((3, 3))))
