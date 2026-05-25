import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from typing import Dict, List, Optional, Set
from modulo_A.avl_tree import AVLTree
from modulo_A.b_plus_tree import BPlusTree
from modulo_A.b_tree import BTree
from modulo_B.sincelejo_graph import SinceRouteGraph
from modulo_B.dijkstra_solver import DijkstraSolver
from models import Node


class SinceRouteCore:
    def __init__(self, graph: SinceRouteGraph):
        self.graph = graph
        self.avl = AVLTree()
        self.bplus = BPlusTree(order=4)
        self.btree = BTree(order=3)
        self.dijkstra = DijkstraSolver(graph)
        self._routes_loaded = False

    def build_index(self) -> None:
        for nid, node in sorted(self.graph.nodes.items()):
            self.avl.insert(nid, node)

    def node_lookup(self, node_id: str) -> Optional[Node]:
        return self.avl.search(node_id)

    def load_routes(self, origen: str,
                    active_edges: Optional[Set[str]] = None) -> List[dict]:
        self.bplus = BPlusTree(order=4)
        self.btree = BTree(order=3)
        rutas = self.dijkstra.all_routes_from(origen, active_edges)
        for r in rutas:
            self.bplus.insert(r["costo"], r)
            self.btree.insert(r["costo"], r)
        self._routes_loaded = True
        return rutas

    def routes_under(self, minutes: int) -> List[dict]:
        resultados = self.bplus.range_search(0, minutes - 1)
        return [r["valor"] for r in resultados]

    def routes_in_range(self, mn: int, mx: int) -> List[dict]:
        resultados = self.bplus.range_search(mn, mx)
        return [r["valor"] for r in resultados]

    def smart_route(self, origen: str, destino: str) -> Optional[dict]:
        n_o = self.avl.search(origen)
        n_d = self.avl.search(destino)
        if not n_o or not n_d:
            print(f"Nodo no encontrado: {origen} -> {n_o}, {destino} -> {n_d}")
            return None
        route = self.dijkstra.setp_route(n_o.id, n_d.id)
        if not route:
            return None
        # Asegurar que los nombres existen
        nombres_camino = []
        for nid in route.path:
            if nid in self.graph.nodes:
                nombres_camino.append(self.graph.nodes[nid].nombre)
            else:
                nombres_camino.append(nid)
    
        return {
            "origen": route.origen,
            "destino": route.destino,
            "costo": route.costo,
            "camino": route.path,
            "nombres_camino": nombres_camino
        }

    def avl_payload(self) -> dict:
        return {
            "tree": self.avl.to_dict(self.avl.root),
            "total_nodos": len(self.graph.nodes),
            "inorder": self.avl.inorder_list(),
            "balanceado": self.avl.verify_balance(),
            "setp_nodos": len(self.avl.filter_by_type("setp"))
        }

    def bplus_payload(self) -> dict:
        leaves = self.bplus.leaves_summary()
        return {"leaves": leaves, "total_keys": len(leaves)}

    def btree_payload(self) -> dict:
        return {
            "tree": self.btree.root.to_dict(),
            "keys_inorder": self.btree.traverse(),
            "height": self.btree.height(),
            "key_counts": self.btree.key_counts()
        }
    
    def load_all_routes(self, active_edges: Optional[Set[str]] = None) -> None:
        """Carga rutas desde TODOS los orígenes para búsquedas B+/B-Tree"""
        self.bplus = BPlusTree(order=4)
        self.btree = BTree(order=3)
        for nid in self.graph.nodes:
            rutas = self.dijkstra.all_routes_from(nid, active_edges)
            for r in rutas:
                self.bplus.insert(r["costo"], r)
                self.btree.insert(r["costo"], r)
        self._routes_loaded = True
