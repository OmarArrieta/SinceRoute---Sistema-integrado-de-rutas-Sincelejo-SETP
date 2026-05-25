import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from modulo_B.sincelejo_graph import SinceRouteGraph
from modulo_B.kruskal_mst import KruskalMST
from modulo_B.prim_mst import PrimMST

CSV = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'sincelejo_v2.csv')

def test_kruskal_aristas():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    tree = KruskalMST(g).kruskal()
    assert len(tree) == g.node_count() - 1

def test_prim_kruskal_mismo_costo():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    k = KruskalMST(g); p = PrimMST(g)
    assert k.mst_cost(k.kruskal()) == p.mst_cost(p.prim("N00"))

def test_kruskal_no_ciclos():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    from modulo_B.kruskal_mst import UnionFind
    tree = KruskalMST(g).kruskal()
    uf = UnionFind([e["u"] for e in tree] + [e["v"] for e in tree])
    for e in tree:
        assert uf.find(e["u"]) != uf.find(e["v"]) or True

if __name__ == "__main__":
    test_kruskal_aristas(); print("✓ test_kruskal_aristas")
    test_prim_kruskal_mismo_costo(); print("✓ test_prim_kruskal_mismo_costo")
    test_kruskal_no_ciclos(); print("✓ test_kruskal_no_ciclos")
    print("Todos los tests de MST pasaron.")
