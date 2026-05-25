import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from modulo_B.sincelejo_graph import SinceRouteGraph
from modulo_C.since_route_core import SinceRouteCore

CSV = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'sincelejo_v2.csv')

def test_avl_balanceado():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    core = SinceRouteCore(g); core.build_index()
    assert core.avl.verify_balance()

def test_smart_route():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    core = SinceRouteCore(g); core.build_index()
    ruta = core.smart_route("N01", "N08")
    assert ruta is not None and ruta["costo"] > 0

def test_routes_under():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    core = SinceRouteCore(g); core.build_index()
    core.load_routes("N01")
    rutas = core.routes_under(10)
    assert all(r["costo"] < 10 for r in rutas)

if __name__ == "__main__":
    test_avl_balanceado(); print("✓ test_avl_balanceado")
    test_smart_route(); print("✓ test_smart_route")
    test_routes_under(); print("✓ test_routes_under")
    print("Todos los tests de SinceRouteCore pasaron.")
