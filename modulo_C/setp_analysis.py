import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import heapq
from typing import Dict
from modulo_B.sincelejo_graph import SinceRouteGraph


class SETPAnalysis:
    def __init__(self, graph: SinceRouteGraph):
        self.graph = graph

    def _dijkstra(self, origen: str) -> Dict[str, float]:
        dist = {n: float("inf") for n in self.graph.nodes}
        dist[origen] = 0; pq = [(0, origen)]
        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]: continue
            for e in self.graph.adj[u]:
                nd = d + e.tiempo_min
                if nd < dist[e.destino]:
                    dist[e.destino] = nd; heapq.heappush(pq, (nd, e.destino))
        return dist

    def average_path_length(self) -> float:
        total = 0; count = 0
        for n in self.graph.nodes:
            for d in self._dijkstra(n).values():
                if d != float("inf") and d > 0:
                    total += d; count += 1
        return round(total / count, 2) if count else 0.0

    def network_diameter(self) -> float:
        diam = 0
        for n in self.graph.nodes:
            for d in self._dijkstra(n).values():
                if d != float("inf") and d > diam: diam = d
        return diam

    def clustering_coefficient(self) -> float:
        coeffs = []
        for node in self.graph.nodes:
            nbrs = {e.destino for e in self.graph.undirected_adj.get(node, [])}
            if len(nbrs) < 2: continue
            links = sum(
                1 for u in nbrs
                for e in self.graph.undirected_adj.get(u, [])
                if e.destino in nbrs
            )
            coeffs.append(links / (len(nbrs) * (len(nbrs) - 1)))
        return round(sum(coeffs) / len(coeffs), 4) if coeffs else 0.0

    def setp_benefit_score(self) -> float:
        setp_edges = [e for elist in self.graph.adj.values() for e in elist if e.is_setp]
        if not setp_edges: return 0.0
        score = sum(max(0, 10 - e.tiempo_min) + e.capacidad / 100 for e in setp_edges)
        return round(score / len(setp_edges), 2)

    def impact_report(self) -> dict:
        return {
            "promedio_camino": self.average_path_length(),
            "diametro": self.network_diameter(),
            "clustering": self.clustering_coefficient(),
            "setp_impact": self.setp_benefit_score()
        }
    
    def compare(self) -> dict:
        """Compara métricas SIN SETP vs CON SETP"""
        # Guardar estado original de aristas SETP
        original_setp_status = {}
        for edges in self.graph.adj.values():
            for e in edges:
                original_setp_status[(e.origen, e.destino)] = e.is_setp
                e.is_setp = False
    
        # Calcular SIN SETP
        prom_sin = self.average_path_length()
        diam_sin = self.network_diameter()
    
        # Restaurar SETP
        for (o, d), val in original_setp_status.items():
            for edges in self.graph.adj.values():
                for e in edges:
                    if e.origen == o and e.destino == d:
                        e.is_setp = val
    
        # Calcular CON SETP (ya está)
        prom_con = self.average_path_length()
        diam_con = self.network_diameter()
    
        mejora_prom = round((prom_con - prom_sin) / prom_sin * 100, 1)
        mejora_diam = round((diam_con - diam_sin) / diam_sin * 100, 1)
    
        return {
            "sin_setp": {"longitud_media": prom_sin, "diametro": diam_sin},
            "con_setp": {"longitud_media": prom_con, "diametro": diam_con},
            "mejora": {"longitud": mejora_prom, "diametro": mejora_diam},
            "cumple_condicion": mejora_prom <= -20 and mejora_diam <= -20
        }
