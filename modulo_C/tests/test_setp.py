import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from modulo_B.sincelejo_graph import SinceRouteGraph
from modulo_C.setp_analysis import SETPAnalysis

CSV = os.path.join(os.path.dirname(__file__), '..', '..', 'data', 'sincelejo_v2.csv')

def test_average_path_positive():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    avg = SETPAnalysis(g).average_path_length()
    assert avg > 0

def test_diameter_positive():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    d = SETPAnalysis(g).network_diameter()
    assert d > 0

def test_setp_impact_positive():
    g = SinceRouteGraph(); g.load_from_csv(CSV)
    score = SETPAnalysis(g).setp_benefit_score()
    assert score > 0

if __name__ == "__main__":
    test_average_path_positive(); print("✓ test_average_path_positive")
    test_diameter_positive(); print("✓ test_diameter_positive")
    test_setp_impact_positive(); print("✓ test_setp_impact_positive")
    print("Todos los tests de SETP pasaron.")
