import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from typing import Dict, List, Optional, Tuple
from modulo_B.sincelejo_graph import SinceRouteGraph


class BellmanFordSolver:
    def __init__(self, graph: SinceRouteGraph):
        self.graph = graph

    def _weight(self, edge) -> int:
        return max(1, edge.tiempo_min - 3) if edge.is_setp else edge.tiempo_min

    def bellman_ford(self, origen: str
                     ) -> Optional[Tuple[Dict[str, float], Dict[str, Optional[str]]]]:
        if origen not in self.graph.nodes:
            return None
        dist: Dict[str, float] = {n: float("inf") for n in self.graph.nodes}
        prev: Dict[str, Optional[str]] = {n: None for n in self.graph.nodes}
        dist[origen] = 0
        all_edges = [(e.origen, e.destino, self._weight(e))
                     for edges in self.graph.adj.values() for e in edges]
        for _ in range(len(self.graph.nodes) - 1):
            updated = False
            for u, v, w in all_edges:
                if dist[u] != float("inf") and dist[u] + w < dist[v]:
                    dist[v] = dist[u] + w; prev[v] = u; updated = True
            if not updated: break
        if self._has_negative_cycle(dist):
            return None
        return dist, prev

    def _has_negative_cycle(self, dist: Dict[str, float]) -> bool:
        for edges in self.graph.adj.values():
            for e in edges:
                if dist[e.origen] != float("inf") and dist[e.origen] + self._weight(e) < dist[e.destino]:
                    return True
        return False

    def all_routes_from(self, origen: str) -> Optional[List[dict]]:
        result = self.bellman_ford(origen)
        if result is None: return None
        dist, prev = result
        rutas = []
        for dest, cost in sorted(dist.items(), key=lambda x: x[1]):
            if dest == origen or cost == float("inf"): continue
            path = self._reconstruct(prev, origen, dest)
            rutas.append({
                "destino": dest,
                "nombre_destino": self.graph.nodes[dest].nombre,
                "costo": int(cost),
                "camino": path,
                "nombres_camino": [self.graph.nodes[n].nombre for n in path]
            })
        return rutas

    def _reconstruct(self, prev, origen, destino) -> List[str]:
        path = []; cur = destino
        while cur is not None:
            path.append(cur)
            if cur == origen: break
            cur = prev.get(cur)
        if not path or path[-1] != origen: return []
        return list(reversed(path))
