import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from collections import defaultdict, deque
from typing import Dict, List, Tuple
from modulo_B.sincelejo_graph import SinceRouteGraph


class FlowNetwork:
    def __init__(self, graph: SinceRouteGraph):
        self.graph = graph
        self.nodes = list(graph.nodes.keys())
        self.cap: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        self.neighbors: Dict[str, set] = defaultdict(set)
        
        for elist in graph.adj.values():
            for e in elist:
                c = e.capacidad
                self.cap[e.origen][e.destino] += c
                self.neighbors[e.origen].add(e.destino)
                self.neighbors[e.destino].add(e.origen)
        
        # Guardar capacidades originales para restaurarlas después
        self.original_cap = {}
        for u in self.cap:
            for v in self.cap[u]:
                self.original_cap[(u, v)] = self.cap[u][v]

    def _is_setp_edge(self, u: str, v: str) -> bool:
        """Verifica si la arista u->v es SETP"""
        for e in self.graph.adj.get(u, []):
            if e.destino == v:
                return e.is_setp
        return False

    def _reset_capacities(self):
        """Restaura las capacidades originales"""
        for (u, v), val in self.original_cap.items():
            self.cap[u][v] = val

    def edmonds_karp(self, source: str, sink: str) -> Tuple[int, List[dict]]:
        """Edmonds-Karp estándar"""
        # Hacer una copia de las capacidades actuales
        cap = defaultdict(lambda: defaultdict(int))
        for u in self.cap:
            for v in self.cap[u]:
                cap[u][v] = self.cap[u][v]
        
        flow_on: Dict[str, Dict[str, int]] = defaultdict(lambda: defaultdict(int))
        max_flow = 0
        
        while True:
            parent: Dict[str, str] = {}
            visited = {source}
            queue = deque([source])
            found = False
            
            while queue and not found:
                u = queue.popleft()
                for v in self.neighbors[u]:
                    if v not in visited and cap[u][v] > 0:
                        visited.add(v)
                        parent[v] = u
                        if v == sink:
                            found = True
                            break
                        queue.append(v)
            
            if not found:
                break
            
            # Encontrar cuello de botella
            pf = float("inf")
            v = sink
            while v != source:
                u = parent[v]
                pf = min(pf, cap[u][v])
                v = u
            
            # Actualizar capacidades residuales
            v = sink
            while v != source:
                u = parent[v]
                cap[u][v] -= pf
                cap[v][u] += pf
                flow_on[u][v] += pf
                v = u
            
            max_flow += int(pf)
        
        aristas = [
            {"u": u, "v": v, "flujo": flow_on[u][v], "capacidad": self.cap[u][v]}
            for u in flow_on for v in flow_on[u] if flow_on[u][v] > 0
        ]
        return max_flow, aristas

    def edmonds_karp_setp_boost(self, source: str, sink: str) -> Tuple[int, List[dict]]:
        """Edmonds-Karp con boost del 50% en aristas SETP"""
        # Aplicar boost a aristas SETP
        for u in self.cap:
            for v in self.cap[u]:
                if self._is_setp_edge(u, v):
                    self.cap[u][v] = int(self.cap[u][v] * 1.5)
        
        # Calcular flujo
        flujo, aristas = self.edmonds_karp(source, sink)
        
        # Restaurar capacidades originales
        self._reset_capacities()
        
        return flujo, aristas

    def min_cut(self, source: str, sink: str) -> List[Tuple[str, str]]:
        """Calcula el corte mínimo (conjunto S del corte)"""
        self.edmonds_karp(source, sink)
        visited = set()
        queue = deque([source])
        visited.add(source)
        
        while queue:
            u = queue.popleft()
            for v in self.neighbors[u]:
                if v not in visited and self.cap[u][v] > 0:
                    visited.add(v)
                    queue.append(v)
        
        return [(u, v) for u in visited for v in self.neighbors[u] if v not in visited]