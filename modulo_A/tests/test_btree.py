import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from modulo_A.b_tree import BTree


def test_insert_and_traverse():
    bt = BTree(order=3)
    pesos = [8, 4, 12, 5, 9, 6, 10, 3, 7]
    for p in pesos:
        bt.insert(p, f"ruta_{p}")
    result = bt.traverse()
    assert result == sorted(set(result)), "El recorrido inorder no está ordenado"


def test_height_less_than_linear():
    bt = BTree(order=3)
    for i in range(1, 35):
        bt.insert(i, f"val_{i}")
    assert bt.height() < 10, f"Altura esperada < 10, obtenida: {bt.height()}"


def test_key_counts():
    bt = BTree(order=3)
    bt.insert(5, "ruta_a")
    bt.insert(5, "ruta_b")
    bt.insert(8, "ruta_c")
    counts = {kc["key"]: kc["count"] for kc in bt.key_counts()}
    assert counts[5] == 2, "Clave 5 debe tener 2 rutas"
    assert counts[8] == 1, "Clave 8 debe tener 1 ruta"


if __name__ == "__main__":
    test_insert_and_traverse()
    print("✓ test_insert_and_traverse")
    test_height_less_than_linear()
    print("✓ test_height_less_than_linear")
    test_key_counts()
    print("✓ test_key_counts")
    print("Todos los tests de B-Tree pasaron.")
