import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from typing import Dict, List
from models import Activity


class PERTCPM:
    def __init__(self, activities: List[Activity]):
        self.acts: Dict[str, Activity] = {a.id: a for a in activities}
        self.succs: Dict[str, List[str]] = {a.id: [] for a in activities}
        for a in activities:
            for p in a.predecesores:
                self.succs.setdefault(p, []).append(a.id)

    def _topo(self) -> List[str]:
        indeg = {n: 0 for n in self.acts}
        for a in self.acts.values():
            for s in self.succs.get(a.id, []):
                indeg[s] += 1
        q = [n for n, d in indeg.items() if d == 0]; order = []
        while q:
            c = q.pop(0); order.append(c)
            for s in self.succs.get(c, []):
                indeg[s] -= 1
                if indeg[s] == 0: q.append(s)
        return order

    def compute_early_late_times(self) -> int:
        order = self._topo()
        for n in order:
            a = self.acts[n]; a.early_start = 0
            for p in a.predecesores:
                pa = self.acts[p]
                a.early_start = max(a.early_start, pa.early_start + pa.duracion)
        mf = max(a.early_start + a.duracion for a in self.acts.values())
        for n in reversed(order):
            a = self.acts[n]; a.late_start = mf - a.duracion
            for s in self.succs.get(n, []):
                sa = self.acts[s]
                a.late_start = min(a.late_start, sa.late_start - a.duracion)
            a.slack = a.late_start - a.early_start
        return mf

    def critical_path(self) -> List[Activity]:
        self.compute_early_late_times()
        return [a for a in self.acts.values() if a.slack == 0]

    def project_duration(self) -> int:
        return self.compute_early_late_times()

    def slack(self, node_id: str) -> int:
        return self.acts[node_id].slack if node_id in self.acts else -1

    def gantt_ascii(self) -> str:
        self.compute_early_late_times()
        lines = ["Actividad | ES | LS | Dur | Slack | Timeline"]
        for a in sorted(self.acts.values(), key=lambda x: x.early_start):
            bar = "." * a.early_start + "#" * a.duracion
            lines.append(f"{a.id:9} | {a.early_start:2} | {a.late_start:2} | {a.duracion:3} | {a.slack:5} | {bar}")
        return "\n".join(lines)
