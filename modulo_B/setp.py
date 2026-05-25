import time
import math
from modulo_B.dijkstra_solver import DijkstraSolver


class SETPAnalyzer:

    def __init__(self, grafo):
        self.grafo = grafo
        self.solver = DijkstraSolver(grafo)

    # ─────────────────────────────────────────────
    # MÉTRICAS
    # ─────────────────────────────────────────────
    def calcular_metricas(self, setp_bonus=0):

        distancias_totales = []
        diametro = 0

        for nodo in self.grafo.nodes:
            dist, _ = self.solver._run(nodo, setp_bonus=setp_bonus)

            for d in dist.values():
                if d < math.inf:
                    distancias_totales.append(d)
                    diametro = max(diametro, d)

        promedio = sum(distancias_totales) / len(distancias_totales)

        return promedio, diametro

    # ─────────────────────────────────────────────
    # COMPARACIÓN
    # ─────────────────────────────────────────────
    def comparar(self):
        t0 = time.time()

        # SIN SETP
        prom_sin, diam_sin = self.calcular_metricas(setp_bonus=0)

        # CON SETP (bonus de -3 min ya definido en tu solver)
        prom_con, diam_con = self.calcular_metricas(setp_bonus=3)

        mejora_prom = ((prom_sin - prom_con) / prom_sin) * 100
        mejora_diam = ((diam_sin - diam_con) / diam_sin) * 100

        t = round(time.time() - t0, 4)

        return {
            "sin_setp": {
                "promedio": round(prom_sin, 2),
                "diametro": round(diam_sin, 2)
            },
            "con_setp": {
                "promedio": round(prom_con, 2),
                "diametro": round(diam_con, 2)
            },
            "mejora": {
                "promedio": round(mejora_prom, 2),
                "diametro": round(mejora_diam, 2)
            },
            "cumple_condicion": mejora_prom >= 20,
            "tiempo_ejecucion": t
        }