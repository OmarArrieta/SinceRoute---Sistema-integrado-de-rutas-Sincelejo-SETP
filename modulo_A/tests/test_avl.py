import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from modulo_A.avl_tree import AVLTree
from models import Node


def make_node(nid, tipo="universidad"):
    return Node(id=nid, nombre=f"Nodo {nid}", tipo=tipo, lat=0.0, lon=0.0)


def test_balance_after_insert():
    avl = AVLTree()
    for i in range(20):
        nid = f"N{i:02d}"
        avl.insert(nid, make_node(nid))
    assert avl.verify_balance(), "AVL desbalanceado tras insertar 20 nodos en orden"


def test_search_existing():
    avl = AVLTree()
    node = make_node("N07", tipo="setp")
    avl.insert("N07", node)
    result = avl.search("N07")
    assert result is not None and result.id == "N07"


def test_filter_by_type_setp():
    avl = AVLTree()
    setp_ids = ["N07", "N09", "N10", "N11", "N12", "N15"]
    for nid in setp_ids:
        avl.insert(nid, make_node(nid, tipo="setp"))
    for nid in ["N00", "N01", "N02", "N03"]:
        avl.insert(nid, make_node(nid, tipo="universidad"))
    setp = avl.filter_by_type("setp")
    assert len(setp) == 6, f"Se esperaban 6 nodos SETP, se obtuvieron {len(setp)}"


if __name__ == "__main__":
    test_balance_after_insert()
    print("✓ test_balance_after_insert")
    test_search_existing()
    print("✓ test_search_existing")
    test_filter_by_type_setp()
    print("✓ test_filter_by_type_setp")
    print("Todos los tests de AVL pasaron.")
