import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from flask import Flask, jsonify, request, render_template
from flask_cors import CORS
import time
from typing import Optional, Set, Dict, Any

from models import Activity
from modulo_B.sincelejo_graph import SinceRouteGraph
from modulo_C.since_route_core import SinceRouteCore
from modulo_B.bellman_ford import BellmanFordSolver
from modulo_B.kruskal_mst import KruskalMST
from modulo_B.prim_mst import PrimMST
from modulo_B.edmonds_karp import FlowNetwork
from modulo_B.pert_cpm import PERTCPM
from modulo_C.setp_analysis import SETPAnalysis

app = Flask(__name__, template_folder=os.path.join(os.path.dirname(__file__), '..', 'templates'))
CORS(app)

CSV_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'sincelejo_v2.csv')

graph = SinceRouteGraph()
graph.load_from_csv(CSV_PATH)

core = SinceRouteCore(graph)
core.build_index()


def _parse_active_edges(raw: list) -> Optional[Set[str]]:
    if not raw:
        return None
    active = set()
    for k in raw:
        parts = k.split("-")
        if len(parts) == 2:
            active.add("-".join(sorted(parts)))
    return active or None


def _pert_activities():
    return [
        Activity("A", "Carga CSV y grafo", 2),
        Activity("B", "AVL de nodos", 1, ["A"]),
        Activity("C", "B-Tree y B+ de rutas", 2, ["A"]),
        Activity("D", "Dijkstra + Bellman-Ford", 3, ["A"]),
        Activity("E", "MST Prim y Kruskal", 2, ["D"]),
        Activity("F", "Edmonds-Karp flujo", 3, ["D"]),
        Activity("G", "Análisis SETP", 2, ["D"]),
        Activity("H", "Integración CLI", 4, ["B", "C", "E", "F", "G"]),
    ]


# ============================================================
# ENDPOINTS PRINCIPALES
# ============================================================

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/grafo")
def get_grafo():
    return jsonify(graph.payload())


# ============================================================
# ÁRBOLES (BLOQUE A)
# ============================================================

@app.route("/avl")
def get_avl():
    try:
        t0 = time.perf_counter()
        payload = core.avl_payload()
        payload["tiempo_ejecucion"] = round(time.perf_counter() - t0, 4)
        return jsonify(payload)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/btree")
def get_btree():
    try:
        if not core._routes_loaded:
            core.load_all_routes()
        t0 = time.perf_counter()
        payload = core.btree_payload()
        payload["tiempo_ejecucion"] = round(time.perf_counter() - t0, 4)
        return jsonify(payload)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/bplus")
def get_bplus():
    try:
        if not core._routes_loaded:
            core.load_all_routes()
        t0 = time.perf_counter()
        payload = core.bplus_payload()
        payload["tiempo_ejecucion"] = round(time.perf_counter() - t0, 4)
        return jsonify(payload)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/rango/<int:a>/<int:b>")
def rango(a: int, b: int):
    try:
        if not core._routes_loaded:
            core.load_all_routes()
        rutas = core.routes_in_range(a, b)
        return jsonify({"rutas": rutas, "total": len(rutas)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/rutas_menores/<int:m>")
def rutas_menores(m: int):
    """Rutas con costo menor a m minutos (usando B+ Tree)"""
    try:
        if not core._routes_loaded:
            core.load_all_routes()
        rutas = core.routes_under(m)
        return jsonify({"rutas": rutas, "total": len(rutas)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/accesibilidad/<nodo>")
def accesibilidad(nodo: str):
    try:
        if nodo not in graph.nodes:
            return jsonify({"error": f"Nodo {nodo} no existe"}), 404
        dist, _ = core.dijkstra.dijkstra(nodo)
        total = len(graph.nodes) - 1
        alc = sum(1 for n, d in dist.items() if n != nodo and d < 20)
        return jsonify({
            "alcanzables": alc,
            "total": total,
            "porcentaje": round(alc / total * 100, 1) if total else 0
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# GRAFOS Y RUTAS (BLOQUE B)
# ============================================================

@app.route("/dijkstra/<origen>", methods=["POST"])
def get_dijkstra(origen: str):
    try:
        data = request.get_json(silent=True) or {}
        active = _parse_active_edges(data.get("aristas_activas", []))
        t0 = time.perf_counter()
        rutas = core.load_routes(origen, active)
        elapsed = round(time.perf_counter() - t0, 4)
        return jsonify({
            "origen": origen,
            "nombre_origen": graph.nodes[origen].nombre,
            "rutas": rutas,
            "tiempo_ejecucion": elapsed
        })
    except KeyError as e:
        return jsonify({"error": f"Nodo {e} no existe"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/ruta-normal/<origen>/<destino>")
def ruta_normal(origen: str, destino: str):
    """Dijkstra sin preferencia SETP"""
    try:
        t0 = time.perf_counter()
        dist, prev = core.dijkstra.dijkstra(origen)
        costo = dist.get(destino)
        path = core.dijkstra.reconstruct_path(prev, origen, destino)
        elapsed = time.perf_counter() - t0
        
        if costo is None or costo == float("inf"):
            return jsonify({"error": "No hay ruta"}), 404
        
        return jsonify({
            "origen": origen,
            "nombre_origen": graph.nodes[origen].nombre,
            "destino": destino,
            "nombre_destino": graph.nodes[destino].nombre,
            "costo_minutos": int(costo),
            "camino": path,
            "nombres_camino": [graph.nodes[n].nombre for n in path],
            "tiempo_ejecucion": elapsed
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/setp-route/<origen>/<destino>")
def get_setp_route(origen: str, destino: str):
    try:
        t0 = time.perf_counter()
        ruta = core.smart_route(origen, destino)
        elapsed = round(time.perf_counter() - t0, 4)
        
        if not ruta:
            return jsonify({"error": f"No hay ruta entre {origen} y {destino}"}), 404
        
        # Asegurar que los nombres existen
        nombre_origen = graph.nodes[origen].nombre if origen in graph.nodes else origen
        nombre_destino = graph.nodes[destino].nombre if destino in graph.nodes else destino
        
        return jsonify({
            "origen": origen,
            "destino": destino,
            "nombre_origen": nombre_origen,
            "nombre_destino": nombre_destino,
            "costo_minutos": ruta["costo"],
            "camino": ruta["camino"],
            "nombres_camino": ruta["nombres_camino"],
            "tiempo_ejecucion": elapsed
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/bellman-ford/<origen>")
def get_bellman_ford(origen: str):
    try:
        if origen not in graph.nodes:
            return jsonify({"error": f"Nodo {origen} no existe"}), 404
        t0 = time.perf_counter()
        solver = BellmanFordSolver(graph)
        rutas = solver.all_routes_from(origen)
        if rutas is None:
            return jsonify({"error": "Ciclo negativo detectado"}), 400
        elapsed = round(time.perf_counter() - t0, 4)
        return jsonify({
            "algoritmo": "Bellman-Ford",
            "origen": origen,
            "nombre_origen": graph.nodes[origen].nombre,
            "rutas": rutas,
            "tiempo_ejecucion": elapsed
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# ÁRBOL DE EXPANSIÓN MÍNIMA (MST)
# ============================================================

@app.route("/prim/<inicio>")
def get_prim(inicio: str):
    try:
        if inicio not in graph.nodes:
            return jsonify({"error": f"Nodo {inicio} no existe"}), 404
        t0 = time.perf_counter()
        solver = PrimMST(graph)
        aristas = solver.prim(inicio)
        elapsed = round(time.perf_counter() - t0, 4)
        return jsonify({
            "algoritmo": "Prim MST",
            "inicio": inicio,
            "aristas": aristas,
            "costo_total": solver.mst_cost(aristas),
            "aristas_incluidas": len(aristas),
            "tiempo_ejecucion": elapsed
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/prim-setp/<inicio>")
def get_prim_setp(inicio: str):
    try:
        if inicio not in graph.nodes:
            return jsonify({"error": f"Nodo {inicio} no existe"}), 404
        t0 = time.perf_counter()
        solver = PrimMST(graph)
        aristas = solver.prim_setp_first(inicio)
        elapsed = round(time.perf_counter() - t0, 4)
        return jsonify({
            "algoritmo": "Prim MST (prioridad SETP)",
            "inicio": inicio,
            "aristas": aristas,
            "costo_total": solver.mst_cost(aristas),
            "aristas_incluidas": len(aristas),
            "tiempo_ejecucion": elapsed
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/kruskal")
def get_kruskal():
    try:
        t0 = time.perf_counter()
        solver = KruskalMST(graph)
        aristas = solver.kruskal()
        elapsed = round(time.perf_counter() - t0, 4)
        return jsonify({
            "algoritmo": "Kruskal MST",
            "aristas": aristas,
            "costo_total": solver.mst_cost(aristas),
            "aristas_incluidas": len(aristas),
            "tiempo_ejecucion": elapsed
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/kruskal-setp")
def get_kruskal_setp():
    try:
        t0 = time.perf_counter()
        solver = KruskalMST(graph)
        aristas = solver.kruskal_setp_weighted()
        elapsed = round(time.perf_counter() - t0, 4)
        return jsonify({
            "algoritmo": "Kruskal MST (prioridad SETP)",
            "aristas": aristas,
            "costo_total": solver.mst_cost(aristas),
            "aristas_incluidas": len(aristas),
            "tiempo_ejecucion": elapsed
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# FLUJO MÁXIMO
# ============================================================

@app.route("/flujo-maximo/<fuente>/<sumidero>")
def get_flujo_maximo(fuente: str, sumidero: str):
    try:
        if fuente not in graph.nodes:
            return jsonify({"error": f"Nodo {fuente} no existe"}), 404
        if sumidero not in graph.nodes:
            return jsonify({"error": f"Nodo {sumidero} no existe"}), 404
        t0 = time.perf_counter()
        flow_network = FlowNetwork(graph)
        flujo, aristas_flujo = flow_network.edmonds_karp(fuente, sumidero)
        elapsed = round(time.perf_counter() - t0, 4)
        return jsonify({
            "algoritmo": "Edmonds-Karp",
            "fuente": fuente,
            "sumidero": sumidero,
            "flujo_maximo": flujo,
            "aristas_flujo": aristas_flujo,
            "tiempo_ejecucion": elapsed
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/flujo-maximo-setp/<fuente>/<sumidero>")
def get_flujo_maximo_setp(fuente: str, sumidero: str):
    try:
        if fuente not in graph.nodes:
            return jsonify({"error": f"Nodo {fuente} no existe"}), 404
        if sumidero not in graph.nodes:
            return jsonify({"error": f"Nodo {sumidero} no existe"}), 404
        t0 = time.perf_counter()
        flow_network = FlowNetwork(graph)
        flujo, aristas_flujo = flow_network.edmonds_karp_setp_boost(fuente, sumidero)
        elapsed = round(time.perf_counter() - t0, 4)
        return jsonify({
            "algoritmo": "Edmonds-Karp (SETP Boost +50%)",
            "fuente": fuente,
            "sumidero": sumidero,
            "flujo_maximo": flujo,
            "aristas_flujo": aristas_flujo,
            "tiempo_ejecucion": elapsed
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# PERT/CPM
# ============================================================

@app.route("/camino-critico")
def get_camino_critico():
    try:
        t0 = time.perf_counter()
        pert = PERTCPM(_pert_activities())
        critical = pert.critical_path()
        duracion_total = pert.project_duration()
        nodos_camino = [a.id for a in sorted(critical, key=lambda x: x.early_start)]
        elapsed = round(time.perf_counter() - t0, 4)
        return jsonify({
            "algoritmo": "PERT/CPM",
            "camino_critico": [
                {
                    "id": a.id,
                    "nombre": a.nombre,
                    "duracion": a.duracion,
                    "early_start": a.early_start,
                    "late_start": a.late_start,
                    "slack": a.slack
                }
                for a in critical
            ],
            "nodos_camino": nodos_camino,
            "duracion_total": duracion_total,
            "tiempo_ejecucion": elapsed
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# ANÁLISIS SETP Y REPORTES
# ============================================================

@app.route("/setp-analysis")
def get_setp_analysis():
    try:
        t0 = time.perf_counter()
        result = SETPAnalysis(graph).impact_report()
        result["tiempo_ejecucion"] = round(time.perf_counter() - t0, 4)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/reporte")
def reporte():
    """Reporte de accesibilidad (para compatibilidad con HTML)"""
    try:
        origen = "N01"
        dist, _ = core.dijkstra.dijkstra(origen)
        all_nodes = [n for n in graph.nodes if n != origen]
        setp_nodes = {n for n, info in graph.nodes.items() if info.es_setp}
        sin_setp_nodes = [n for n in all_nodes if n not in setp_nodes]
        alc_sin = sum(1 for n in sin_setp_nodes if dist.get(n, float("inf")) < 20)
        alc_con = sum(1 for n in all_nodes if dist.get(n, float("inf")) < 20)
        pct_sin = round(alc_sin / len(sin_setp_nodes) * 100, 1) if sin_setp_nodes else 0
        pct_con = round(alc_con / len(all_nodes) * 100, 1) if all_nodes else 0
        return jsonify({
            "sin_setp": {"alcanzables": alc_sin, "porcentaje": pct_sin},
            "con_setp": {"alcanzables": alc_con, "porcentaje": pct_con},
            "mejora": round(pct_con - pct_sin, 1)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/reporte-accesibilidad")
def reporte_accesibilidad():
    try:
        origen = "N01"
        
        dist_sin, _ = core.dijkstra.dijkstra(origen)
        dist_con, _ = core.dijkstra._run(origen, setp_bonus=3)
        
        all_nodes = [n for n in graph.nodes if n != origen]
        setp_nodes = {n for n, info in graph.nodes.items() if info.es_setp}
        sin_setp_nodes = [n for n in all_nodes if n not in setp_nodes]
        
        alc_sin = sum(1 for n in sin_setp_nodes if dist_sin.get(n, float("inf")) < 20)
        alc_con = sum(1 for n in all_nodes if dist_con.get(n, float("inf")) < 20)
        
        pct_sin = round(alc_sin / len(sin_setp_nodes) * 100, 1) if sin_setp_nodes else 0
        pct_con = round(alc_con / len(all_nodes) * 100, 1) if all_nodes else 0
        
        return jsonify({
            "origen": origen,
            "nombre_origen": graph.nodes[origen].nombre,
            "sin_setp": {
                "nodos_analizados": len(sin_setp_nodes),
                "alcanzables_menos_20min": alc_sin,
                "porcentaje": pct_sin
            },
            "con_setp": {
                "nodos_analizados": len(all_nodes),
                "alcanzables_menos_20min": alc_con,
                "porcentaje": pct_con
            },
            "mejora_porcentual": round(pct_con - pct_sin, 1)
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/compare-setp")
def compare_setp():
    try:
        t0 = time.perf_counter()
        analysis = SETPAnalysis(graph)
        
        # Calcular métricas actuales (con SETP)
        prom_con = analysis.average_path_length()
        diam_con = analysis.network_diameter()
        
        # Temporalmente deshabilitar SETP
        for edges in graph.adj.values():
            for e in edges:
                e.is_setp = False
        
        prom_sin = analysis.average_path_length()
        diam_sin = analysis.network_diameter()
        
        # Restaurar SETP (recargar grafo)
        graph.load_from_csv(CSV_PATH)
        core.build_index()
        
        elapsed = round(time.perf_counter() - t0, 4)
        
        mejora_prom = round((prom_con - prom_sin) / prom_sin * 100, 1) if prom_sin > 0 else 0
        mejora_diam = round((diam_con - diam_sin) / diam_sin * 100, 1) if diam_sin > 0 else 0
        
        resultado = {
            "sin_setp": {"longitud_media": prom_sin, "diametro": diam_sin},
            "con_setp": {"longitud_media": prom_con, "diametro": diam_con},
            "mejora": {"longitud": mejora_prom, "diametro": mejora_diam},
            "tiempo_ejecucion": elapsed,
            "cumple_condicion": mejora_prom <= -20 and mejora_diam <= -20
        }
        
        return jsonify(resultado)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# BÚSQUEDA Y BENCHMARK
# ============================================================

@app.route("/buscar-nodo/<identificador>")
def buscar_nodo(identificador: str):
    try:
        nodo = core.node_lookup(identificador)
        if not nodo:
            for nid, n in graph.nodes.items():
                if n.nombre.lower() == identificador.lower():
                    nodo = n
                    break
        if nodo:
            return jsonify({
                "id": nodo.id,
                "nombre": nodo.nombre,
                "tipo": nodo.tipo,
                "es_setp": nodo.es_setp,
                "lat": nodo.lat,
                "lon": nodo.lon
            })
        return jsonify({"error": "Nodo no encontrado"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/benchmark")
def benchmark():
    try:
        resultados = {}
        
        t0 = time.perf_counter()
        for _ in range(100):
            core.node_lookup("N07")
        resultados["avl_100_busquedas_ms"] = round((time.perf_counter() - t0) * 1000, 2)
        
        t0 = time.perf_counter()
        for _ in range(10):
            core.smart_route("N01", "N08")
        resultados["smart_route_10_ejecuciones_ms"] = round((time.perf_counter() - t0) * 1000, 2)
        
        t0 = time.perf_counter()
        flow_network = FlowNetwork(graph)
        flow_network.edmonds_karp_setp_boost("N01", "N08")
        resultados["flujo_maximo_ms"] = round((time.perf_counter() - t0) * 1000, 2)
        
        return jsonify(resultados)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# MODO DEMO
# ============================================================

@app.route("/demo/<origen>/<destino>")
def demo(origen: str, destino: str):
    try:
        t0 = time.perf_counter()
        
        if origen not in graph.nodes:
            return jsonify({"error": f"Nodo origen {origen} no existe"}), 404
        if destino not in graph.nodes:
            return jsonify({"error": f"Nodo destino {destino} no existe"}), 404
        
        dist_normal, _ = core.dijkstra.dijkstra(origen)
        ruta_normal_min = dist_normal.get(destino, float("inf"))
        
        ruta_setp_obj = core.dijkstra.setp_route(origen, destino)
        ruta_setp_min = ruta_setp_obj.costo if ruta_setp_obj else None
        
        flow_network = FlowNetwork(graph)
        flujo_maximo, _ = flow_network.edmonds_karp_setp_boost(origen, destino)
        
        elapsed = round(time.perf_counter() - t0, 4)
        cumple_tiempo = elapsed < 1.0
        
        return jsonify({
            "modo": "demo",
            "origen": origen,
            "nombre_origen": graph.nodes[origen].nombre,
            "destino": destino,
            "nombre_destino": graph.nodes[destino].nombre,
            "ruta_normal_minutos": ruta_normal_min if ruta_normal_min != float("inf") else None,
            "ruta_setp_minutos": ruta_setp_min,
            "flujo_maximo_personas_hora": flujo_maximo,
            "tiempo_ejecucion_segundos": elapsed,
            "cumple_tiempo_1s": cumple_tiempo
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":
    print("=" * 50)
    print("SinceRoute API Server")
    print("=" * 50)
    print(f"CSV: {CSV_PATH}")
    print(f"Nodos: {graph.node_count()}")
    print(f"Aristas: {graph.edge_count()}")
    print(f"AVL balanceado: {core.avl.verify_balance()}")
    print("=" * 50)
    print("Servidor iniciado en http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, port=5000)