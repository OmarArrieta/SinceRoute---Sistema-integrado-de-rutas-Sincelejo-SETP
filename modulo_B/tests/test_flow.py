import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from modulo_B.sincelejo_graph import SinceRouteGraph
from modulo_B.edmonds_karp import FlowNetwork

CSV = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'sincelejo_v2.csv')

def test_flujo_positivo():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    flujo, _ = FlowNetwork(g).edmonds_karp("N01", "N08")
    assert flujo > 0

def test_flujo_con_setp_mayor():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    flujo, _ = FlowNetwork(g).edmonds_karp("N01", "N08")
    assert flujo > 460, f"Flujo con SETP debe superar 460 p/h, obtenido: {flujo}"

def test_aristas_flujo_no_vacias():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    _, aristas = FlowNetwork(g).edmonds_karp("N01", "N08")
    assert len(aristas) > 0

if __name__ == "__main__":
    test_flujo_positivo(); print("✓ test_flujo_positivo")
    test_flujo_con_setp_mayor(); print("✓ test_flujo_con_setp_mayor")
    test_aristas_flujo_no_vacias(); print("✓ test_aristas_flujo_no_vacias")
    print("Todos los tests de flujo pasaron.")
