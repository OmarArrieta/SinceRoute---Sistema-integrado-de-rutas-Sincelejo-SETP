import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from modulo_B.sincelejo_graph import SinceRouteGraph

CSV = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'sincelejo_v2.csv')

def test_load_nodes():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    assert g.node_count() == 20, f"Se esperaban 20 nodos, hay {g.node_count()}"

def test_connected():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    assert g.is_connected(), "El grafo debe ser conexo"

def test_setp_subgraph():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    setp = [n for n, info in g.nodes.items() if info.es_setp]
    assert len(setp) == 6, f"Se esperaban 6 nodos SETP, hay {len(setp)}"

if __name__ == "__main__":
    test_load_nodes(); print("✓ test_load_nodes")
    test_connected(); print("✓ test_connected")
    test_setp_subgraph(); print("✓ test_setp_subgraph")
    print("Todos los tests de grafo pasaron.")
