import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))

from modulo_A.b_plus_tree import BPlusTree


def test_range_search():
    bp = BPlusTree(order=4)
    for i in [3, 5, 8, 10, 12, 15, 18, 20]:
        bp.insert(i, {"costo": i, "destino": f"N{i:02d}"})
    result = bp.range_search(5, 12)
    keys = [r["clave"] for r in result]
    assert keys == sorted(keys), "Resultados no ordenados"
    assert all(5 <= k <= 12 for k in keys), "Claves fuera del rango"


def test_insert_duplicate_keys():
    bp = BPlusTree(order=4)
    bp.insert(10, "ruta_a")
    bp.insert(10, "ruta_b")
    result = bp.range_search(10, 10)
    assert len(result) == 2, "Deben existir 2 valores para la clave 10"


def test_leaves_linked():
    bp = BPlusTree(order=4)
    for i in range(1, 12):
        bp.insert(i, f"val_{i}")
    leaves = bp.leaves_summary()
    keys = [l["key"] for l in leaves]
    assert keys == sorted(keys), "Las hojas no están enlazadas en orden"


if __name__ == "__main__":
    test_range_search()
    print("✓ test_range_search")
    test_insert_duplicate_keys()
    print("✓ test_insert_duplicate_keys")
    test_leaves_linked()
    print("✓ test_leaves_linked")
    print("Todos los tests de B+ pasaron.")
