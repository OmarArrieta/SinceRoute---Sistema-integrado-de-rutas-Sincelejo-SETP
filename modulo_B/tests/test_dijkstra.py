import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from modulo_B.sincelejo_graph import SinceRouteGraph
from modulo_B.dijkstra_solver import DijkstraSolver

CSV = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'sincelejo_v2.csv')

def test_ruta_directa_setp():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    s = DijkstraSolver(g)
    dist, _ = s.dijkstra("N01")
    assert dist["N07"] == 4, f"N01->N07 debe ser 4 min, obtenido: {dist['N07']}"

def test_all_routes_from():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    rutas = DijkstraSolver(g).all_routes_from("N01")
    assert len(rutas) == 19, f"Se esperaban 19 rutas, hay {len(rutas)}"

def test_setp_route():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    ruta = DijkstraSolver(g).setp_route("N01", "N08")
    assert ruta is not None and ruta.es_setp

if __name__ == "__main__":
    test_ruta_directa_setp(); print("✓ test_ruta_directa_setp")
    test_all_routes_from(); print("✓ test_all_routes_from")
    test_setp_route(); print("✓ test_setp_route")
    print("Todos los tests de Dijkstra pasaron.")
