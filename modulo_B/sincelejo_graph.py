import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import csv
from collections import defaultdict
from typing import Dict, List
from models import Node, Edge


class SinceRouteGraph:
    def __init__(self):
        self.nodes: Dict[str, Node] = {}
        self.adj: Dict[str, List[Edge]] = defaultdict(list)
        self.undirected_adj: Dict[str, List[Edge]] = defaultdict(list)

    def load_from_csv(self, path: str) -> None:
        with open(path, encoding="utf-8") as f:
            reader = csv.reader(f)
            section = None
            headers = None
            for row in reader:
                if not row:
                    continue
                if row[0].strip() == "NODES":
                    section = "nodes"; headers = None; continue
                if row[0].strip() == "EDGES":
                    section = "edges"; headers = None; continue
                if section == "nodes":
                    if headers is None:
                        headers = [h.strip() for h in row]; continue
                    d = dict(zip(headers, [v.strip() for v in row]))
                    self.nodes[d["id"]] = Node(
                        id=d["id"], nombre=d["nombre"], tipo=d["tipo"],
                        lat=float(d["lat"]), lon=float(d["lon"]),
                        es_setp=d.get("is_setp", "false").lower() == "true"
                    )
                elif section == "edges":
                    if headers is None:
                        headers = [h.strip() for h in row]; continue
                    d = dict(zip(headers, [v.strip() for v in row]))
                    o, dest = d["origen"], d["destino"]
                    t = int(d["tiempo_min"]); cap = int(d["capacidad"])
                    bi = d.get("bidireccional", "false").lower() == "true"
                    setp = d.get("is_setp", "false").lower() == "true"
                    e = Edge(o, dest, t, cap, bi, setp)
                    self.adj[o].append(e)
                    self.undirected_adj[o].append(e)
                    if bi:
                        rev = Edge(dest, o, t, cap, bi, setp)
                        self.adj[dest].append(rev)
                        self.undirected_adj[dest].append(rev)

    def node_count(self) -> int:
        return len(self.nodes)

    def edge_count(self) -> int:
        seen = set(); count = 0
        for edges in self.adj.values():
            for e in edges:
                k = tuple(sorted([e.origen, e.destino]))
                if k not in seen:
                    seen.add(k); count += 1
        return count

    def is_connected(self) -> bool:
        if not self.nodes: return True
        start = next(iter(self.nodes))
        visited = set(); stack = [start]
        while stack:
            u = stack.pop()
            if u in visited: continue
            visited.add(u)
            for e in self.undirected_adj[u]:
                if e.destino not in visited:
                    stack.append(e.destino)
        return len(visited) == len(self.nodes)

    def has_cycle(self) -> bool:
        color = {n: "white" for n in self.nodes}
        def dfs(u):
            color[u] = "gray"
            for e in self.adj[u]:
                if color[e.destino] == "gray": return True
                if color[e.destino] == "white" and dfs(e.destino): return True
            color[u] = "black"; return False
        for n in self.nodes:
            if color[n] == "white" and dfs(n): return True
        return False

    def payload(self) -> dict:
        nodos = {}
        for nid, n in self.nodes.items():
            nodos[nid] = {"id": n.id, "nombre": n.nombre, "tipo": n.tipo,
                          "lat": n.lat, "lon": n.lon, "es_setp": n.es_setp}
        aristas = []; seen = set()
        for edges in self.undirected_adj.values():
            for e in edges:
                k = "-".join(sorted([e.origen, e.destino]))
                if k not in seen:
                    seen.add(k)
                    aristas.append({"origen": e.origen, "destino": e.destino,
                                    "peso": e.tiempo_min, "is_setp": e.is_setp})
        return {"nodos": nodos, "aristas": aristas}
