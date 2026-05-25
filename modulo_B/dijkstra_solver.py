import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import heapq
from typing import Dict, List, Optional, Set, Tuple
from models import Route
from modulo_B.sincelejo_graph import SinceRouteGraph


class DijkstraSolver:
    def __init__(self, graph: SinceRouteGraph):
        self.graph = graph

    def _run(self, origen: str, active_edges: Optional[Set[str]] = None,
             setp_bonus: int = 0) -> Tuple[Dict[str, float], Dict[str, Optional[str]]]:
        dist: Dict[str, float] = {n: float("inf") for n in self.graph.nodes}
        prev: Dict[str, Optional[str]] = {n: None for n in self.graph.nodes}
        if origen not in self.graph.nodes:
            return dist, prev
        dist[origen] = 0
        pq = [(0, origen)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]: continue
            for e in self.graph.adj[u]:
                k = "-".join(sorted([e.origen, e.destino]))
                if active_edges is not None and k not in active_edges: continue
                w = max(1, e.tiempo_min - setp_bonus) if e.is_setp else e.tiempo_min
                nd = d + w
                if nd < dist[e.destino]:
                    dist[e.destino] = nd; prev[e.destino] = u
                    heapq.heappush(pq, (nd, e.destino))
        return dist, prev

    def dijkstra(self, origen: str, active_edges: Optional[Set[str]] = None
                 ) -> Tuple[Dict[str, float], Dict[str, Optional[str]]]:
        return self._run(origen, active_edges)

    def setp_route(self, origen: str, destino: str,
                   active_edges: Optional[Set[str]] = None) -> Optional[Route]:
        dist, prev = self._run(origen, active_edges, setp_bonus=3)
        if dist[destino] == float("inf"): return None
        path = self.reconstruct_path(prev, origen, destino)
        return Route(origen=origen, destino=destino, path=path,
                     costo=int(dist[destino]), es_setp=True)

    def all_routes_from(self, origen: str,
                        active_edges: Optional[Set[str]] = None) -> List[dict]:
        dist, prev = self._run(origen, active_edges)
        rutas = []
        for dest, cost in sorted(dist.items(), key=lambda x: x[1]):
            if dest == origen or cost == float("inf"): continue
            camino = self.reconstruct_path(prev, origen, dest)
            rutas.append({
                "destino": dest,
                "nombre_destino": self.graph.nodes[dest].nombre,
                "costo": int(cost),
                "camino": camino,
                "nombres_camino": [self.graph.nodes[n].nombre for n in camino]
            })
        return rutas

    def reconstruct_path(self, prev: Dict[str, Optional[str]],
                         origen: str, destino: str) -> List[str]:
        path = []; cur = destino
        while cur is not None:
            path.append(cur)
            if cur == origen: break
            cur = prev.get(cur)
        if not path or path[-1] != origen: return []
        return list(reversed(path))
