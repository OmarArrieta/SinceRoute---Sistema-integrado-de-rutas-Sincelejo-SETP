import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from typing import List
from modulo_B.sincelejo_graph import SinceRouteGraph


class UnionFind:
    def __init__(self, elements: List[str]):
        self.parent = {e: e for e in elements}
        self.rank = {e: 0 for e in elements}

    def find(self, x: str) -> str:
        if self.parent[x] != x:
            self.parent[x] = self.find(self.parent[x])
        return self.parent[x]

    def union(self, a: str, b: str) -> bool:
        ra, rb = self.find(a), self.find(b)
        if ra == rb: return False
        if self.rank[ra] > self.rank[rb]: self.parent[rb] = ra
        elif self.rank[ra] < self.rank[rb]: self.parent[ra] = rb
        else: self.parent[rb] = ra; self.rank[ra] += 1
        return True


class KruskalMST:
    def __init__(self, graph: SinceRouteGraph):
        self.graph = graph

    def _unique_edges(self):
        seen = set(); edges = []
        for elist in self.graph.adj.values():
            for e in elist:
                k = tuple(sorted([e.origen, e.destino]))
                if k not in seen:
                    seen.add(k); edges.append(e)
        return edges

    def kruskal(self) -> List[dict]:
        edges = sorted(self._unique_edges(), key=lambda e: e.tiempo_min)
        uf = UnionFind(list(self.graph.nodes.keys())); tree = []
        for e in edges:
            if uf.union(e.origen, e.destino):
                tree.append({"u": e.origen, "v": e.destino,
                             "peso": e.tiempo_min, "is_setp": e.is_setp})
        return tree

    def kruskal_setp_weighted(self) -> List[dict]:
        edges = sorted(self._unique_edges(), key=lambda e: (not e.is_setp, e.tiempo_min))
        uf = UnionFind(list(self.graph.nodes.keys())); tree = []
        for e in edges:
            if uf.union(e.origen, e.destino):
                tree.append({"u": e.origen, "v": e.destino,
                             "peso": e.tiempo_min, "is_setp": e.is_setp})
        return tree

    def mst_cost(self, tree: List[dict]) -> int:
        return sum(a["peso"] for a in tree)
