import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from modulo_B.pert_cpm import PERTCPM
from models import Activity

def test_critical_path_slack_zero():
    acts = [
        Activity("A","Inicio",2), Activity("B","Tarea",3,["A"]),
        Activity("C","Fin",1,["B"]),
    ]
    cp = PERTCPM(acts).critical_path()
    assert all(a.slack == 0 for a in cp)

def test_project_duration():
    acts = [
        Activity("A","Inicio",2), Activity("B","Tarea",3,["A"]),
        Activity("C","Fin",1,["B"]),
    ]
    assert PERTCPM(acts).project_duration() == 6

def test_gantt_includes_all():
    acts = [Activity("A","A",2), Activity("B","B",3,["A"])]
    gantt = PERTCPM(acts).gantt_ascii()
    assert "A" in gantt and "B" in gantt

if __name__ == "__main__":
    test_critical_path_slack_zero(); print("✓ test_critical_path_slack_zero")
    test_project_duration(); print("✓ test_project_duration")
    test_gantt_includes_all(); print("✓ test_gantt_includes_all")
    print("Todos los tests de PERT pasaron.")
