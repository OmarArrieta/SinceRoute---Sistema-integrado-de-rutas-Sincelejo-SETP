import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import heapq
from typing import List, Optional
from modulo_B.sincelejo_graph import SinceRouteGraph


class PrimMST:
    def __init__(self, graph: SinceRouteGraph):
        self.graph = graph

    def prim(self, start: Optional[str] = None) -> List[dict]:
        if not self.graph.nodes: return []
        start = start or next(iter(self.graph.nodes))
        if start not in self.graph.nodes:
            raise KeyError(f"Nodo {start} no existe")
        visited = {start}; pq = []; tree = []
        for e in self.graph.adj[start]:
            heapq.heappush(pq, (e.tiempo_min, e.tiempo_min, start, e.destino, e.is_setp))
        while pq and len(visited) < len(self.graph.nodes):
            _, real_w, o, dest, is_setp = heapq.heappop(pq)
            if dest in visited: continue
            visited.add(dest)
            tree.append({"u": o, "v": dest, "peso": real_w, "is_setp": is_setp})
            for e in self.graph.adj[dest]:
                if e.destino not in visited:
                    heapq.heappush(pq, (e.tiempo_min, e.tiempo_min, dest, e.destino, e.is_setp))
        return tree

    def prim_setp_first(self, start: Optional[str] = None) -> List[dict]:
        if not self.graph.nodes: return []
        start = start or next(iter(self.graph.nodes))
        if start not in self.graph.nodes:
            raise KeyError(f"Nodo {start} no existe")
        visited = {start}; pq = []; tree = []
        for e in self.graph.adj[start]:
            w = e.tiempo_min * (0.7 if e.is_setp else 1.0)
            heapq.heappush(pq, (w, e.tiempo_min, start, e.destino, e.is_setp))
        while pq and len(visited) < len(self.graph.nodes):
            _, real_w, o, dest, is_setp = heapq.heappop(pq)
            if dest in visited: continue
            visited.add(dest)
            tree.append({"u": o, "v": dest, "peso": real_w, "is_setp": is_setp})
            for e in self.graph.adj[dest]:
                if e.destino not in visited:
                    w = e.tiempo_min * (0.7 if e.is_setp else 1.0)
                    heapq.heappush(pq, (w, e.tiempo_min, dest, e.destino, e.is_setp))
        return tree

    def mst_cost(self, tree: List[dict]) -> int:
        return sum(a["peso"] for a in tree)
