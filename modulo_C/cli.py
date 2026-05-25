import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

import time
from datetime import datetime
from typing import Optional

from modulo_B.sincelejo_graph import SinceRouteGraph
from modulo_C.since_route_core import SinceRouteCore
from modulo_B.bellman_ford import BellmanFordSolver
from modulo_B.kruskal_mst import KruskalMST
from modulo_B.prim_mst import PrimMST
from modulo_B.edmonds_karp import FlowNetwork
from modulo_C.setp_analysis import SETPAnalysis


CSV_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'sincelejo_v2.csv')

# Inicializar grafo y core
graph = SinceRouteGraph()
graph.load_from_csv(CSV_PATH)
core = SinceRouteCore(graph)
core.build_index()

# Cache para rutas precalculadas
_routes_loaded = False

reporte = []


# ============================================================
# UTILIDADES
# ============================================================

def log(accion: str, resultado: str, tiempo: float, extra: str = ""):
    reporte.append({
        "timestamp": datetime.now().strftime("%H:%M:%S"),
        "accion": accion,
        "resultado": resultado,
        "tiempo": round(tiempo, 4),
        "extra": extra
    })


def guardar_reporte():
    with open("reporte_setp.txt", "w", encoding="utf-8") as f:
        f.write("==== REPORTE SETP ====\n\n")
        for r in reporte:
            f.write(f"[{r['timestamp']}] {r['accion']}\n")
            f.write(f"Resultado: {r['resultado']}\n")
            f.write(f"Detalle: {r['extra']}\n")
            f.write(f"Tiempo: {r['tiempo']}s\n\n")
    print("Reporte guardado en reporte_setp.txt")


def validar_nodo(nodo: str) -> bool:
    if nodo not in graph.nodes:
        print(f"Error: Nodo '{nodo}' no existe")
        return False
    return True


def formatear_camino(camino: list) -> str:
    nombres = [graph.nodes[n].nombre for n in camino]
    return " -> ".join(nombres)


# ============================================================
# OPCIONES DEL MENU
# ============================================================

def opcion_buscar_nodo():
    """Buscar nodo por nombre o ID (usando AVL)"""
    nombre = input("Nombre o ID del nodo: ")
    t0 = time.perf_counter()
    
    # Buscar por ID primero
    nodo = core.node_lookup(nombre)
    if not nodo:
        # Buscar por nombre
        for nid, n in graph.nodes.items():
            if n.nombre.lower() == nombre.lower():
                nodo = n
                break
    
    elapsed = time.perf_counter() - t0
    
    if nodo:
        print(f"\nNodo encontrado:")
        print(f"  ID: {nodo.id}")
        print(f"  Nombre: {nodo.nombre}")
        print(f"  Tipo: {nodo.tipo}")
        print(f"  SETP: {nodo.es_setp}")
        print(f"  Lat: {nodo.lat}, Lon: {nodo.lon}")
        log("Buscar nodo", nodo.id, elapsed, nombre)
    else:
        print(f"Nodo '{nombre}' no encontrado")
        log("Buscar nodo", "No encontrado", elapsed, nombre)


def opcion_ruta_normal():
    """Dijkstra sin preferencia SETP"""
    origen = input("Nodo origen: ")
    if not validar_nodo(origen):
        return
    destino = input("Nodo destino: ")
    if not validar_nodo(destino):
        return
    
    t0 = time.perf_counter()
    dist, prev = core.dijkstra.dijkstra(origen)
    costo = dist.get(destino)
    path = core.dijkstra.reconstruct_path(prev, origen, destino)
    elapsed = time.perf_counter() - t0
    
    if costo is not None and costo != float("inf"):
        print(f"\nRuta normal de {graph.nodes[origen].nombre} a {graph.nodes[destino].nombre}:")
        print(f"  Camino: {formatear_camino(path)}")
        print(f"  Tiempo: {int(costo)} minutos")
        print(f"  Tiempo ejecucion: {elapsed:.4f}s")
        log("Ruta normal", f"{int(costo)} min", elapsed, f"{origen}->{destino}")
    else:
        print("No hay ruta disponible")
        log("Ruta normal", "Sin ruta", elapsed, f"{origen}->{destino}")


def opcion_ruta_setp():
    """Dijkstra con preferencia SETP (bonus -3 minutos)"""
    origen = input("Nodo origen: ")
    if not validar_nodo(origen):
        return
    destino = input("Nodo destino: ")
    if not validar_nodo(destino):
        return
    
    t0 = time.perf_counter()
    ruta = core.smart_route(origen, destino)
    elapsed = time.perf_counter() - t0
    
    if ruta:
        print(f"\nRuta SETP de {graph.nodes[origen].nombre} a {graph.nodes[destino].nombre}:")
        print(f"  Camino: {formatear_camino(ruta['camino'])}")
        print(f"  Tiempo: {ruta['costo']} minutos")
        print(f"  Tiempo ejecucion: {elapsed:.4f}s")
        log("Ruta SETP", f"{ruta['costo']} min", elapsed, f"{origen}->{destino}")
    else:
        print("No hay ruta disponible")
        log("Ruta SETP", "Sin ruta", elapsed, f"{origen}->{destino}")


def opcion_flujo_maximo():
    """Flujo máximo con Edmonds-Karp"""
    fuente = input("Nodo fuente: ")
    if not validar_nodo(fuente):
        return
    sumidero = input("Nodo sumidero: ")
    if not validar_nodo(sumidero):
        return
    
    t0 = time.perf_counter()
    flow_network = FlowNetwork(graph)
    flujo, aristas = flow_network.edmonds_karp(fuente, sumidero)
    elapsed = time.perf_counter() - t0
    
    print(f"\nFlujo maximo de {graph.nodes[fuente].nombre} a {graph.nodes[sumidero].nombre}:")
    print(f"  Flujo: {flujo} personas/hora")
    print(f"  Aristas utilizadas: {len(aristas)}")
    print(f"  Tiempo ejecucion: {elapsed:.4f}s")
    log("Flujo maximo", f"{flujo} p/h", elapsed, f"{fuente}->{sumidero}")


def opcion_flujo_maximo_setp():
    """Flujo máximo con boost SETP (+50% capacidad)"""
    fuente = input("Nodo fuente: ")
    if not validar_nodo(fuente):
        return
    sumidero = input("Nodo sumidero: ")
    if not validar_nodo(sumidero):
        return
    
    t0 = time.perf_counter()
    flow_network = FlowNetwork(graph)
    
    # Aplicar boost SETP
    for elist in graph.adj.values():
        for e in elist:
            if e.is_setp:
                e.capacidad = int(e.capacidad * 1.5)
    
    flujo, aristas = flow_network.edmonds_karp(fuente, sumidero)
    elapsed = time.perf_counter() - t0
    
    print(f"\nFlujo maximo con boost SETP de {graph.nodes[fuente].nombre} a {graph.nodes[sumidero].nombre}:")
    print(f"  Flujo: {flujo} personas/hora")
    print(f"  Aristas utilizadas: {len(aristas)}")
    print(f"  Tiempo ejecucion: {elapsed:.4f}s")
    log("Flujo maximo SETP", f"{flujo} p/h", elapsed, f"{fuente}->{sumidero}")


def opcion_mst():
    """Árbol de expansión mínima (comparativa)"""
    print("\n--- MST ---")
    print("1. Prim (estandar)")
    print("2. Prim (prioridad SETP)")
    print("3. Kruskal (estandar)")
    print("4. Kruskal (prioridad SETP)")
    subop = input("Opcion: ")
    
    t0 = time.perf_counter()
    
    if subop == "1":
        solver = PrimMST(graph)
        inicio = next(iter(graph.nodes))
        aristas = solver.prim(inicio)
        costo = solver.mst_cost(aristas)
        algoritmo = "Prim estandar"
    elif subop == "2":
        solver = PrimMST(graph)
        inicio = next(iter(graph.nodes))
        aristas = solver.prim_setp_first(inicio)
        costo = solver.mst_cost(aristas)
        algoritmo = "Prim (prioridad SETP)"
    elif subop == "3":
        solver = KruskalMST(graph)
        aristas = solver.kruskal()
        costo = solver.mst_cost(aristas)
        algoritmo = "Kruskal estandar"
    elif subop == "4":
        solver = KruskalMST(graph)
        aristas = solver.kruskal_setp_weighted()
        costo = solver.mst_cost(aristas)
        algoritmo = "Kruskal (prioridad SETP)"
    else:
        print("Opcion invalida")
        return
    
    elapsed = time.perf_counter() - t0
    
    print(f"\n{algoritmo}:")
    print(f"  Costo total: {costo} minutos")
    print(f"  Aristas incluidas: {len(aristas)}")
    print(f"  Tiempo ejecucion: {elapsed:.4f}s")
    log("MST", f"{costo} min", elapsed, algoritmo)


def opcion_analisis_setp():
    """Análisis de impacto SETP (comparativo)"""
    t0 = time.perf_counter()
    analysis = SETPAnalysis(graph)
    
    # Calcular métricas actuales (con SETP)
    prom_con = analysis.average_path_length()
    diam_con = analysis.network_diameter()
    clustering_con = analysis.clustering_coefficient()
    
    # Temporalmente deshabilitar SETP para comparar
    for edges in graph.adj.values():
        for e in edges:
            e.is_setp = False
    
    prom_sin = analysis.average_path_length()
    diam_sin = analysis.network_diameter()
    clustering_sin = analysis.clustering_coefficient()
    
    # Restaurar SETP
    for edges in graph.adj.values():
        for e in edges:
            if e.origen in graph.nodes and e.destino in graph.nodes:
                nodo_o = graph.nodes[e.origen]
                nodo_d = graph.nodes[e.destino]
                e.is_setp = nodo_o.es_setp or nodo_d.es_setp
    
    elapsed = time.perf_counter() - t0
    
    mejora_prom = ((prom_con - prom_sin) / prom_sin * 100) if prom_sin > 0 else 0
    mejora_diam = ((diam_con - diam_sin) / diam_sin * 100) if diam_sin > 0 else 0
    
    print("\n=== ANALISIS DE IMPACTO SETP ===")
    print("\nMetricas SIN SETP:")
    print(f"  Longitud media de camino: {prom_sin:.2f} min")
    print(f"  Diametro de la red: {diam_sin:.0f} min")
    print(f"  Coeficiente de clustering: {clustering_sin:.4f}")
    
    print("\nMetricas CON SETP:")
    print(f"  Longitud media de camino: {prom_con:.2f} min")
    print(f"  Diametro de la red: {diam_con:.0f} min")
    print(f"  Coeficiente de clustering: {clustering_con:.4f}")
    
    print("\nMejora:")
    print(f"  Longitud media: {mejora_prom:.1f}%")
    print(f"  Diametro: {mejora_diam:.1f}%")
    
    if mejora_prom <= -20 and mejora_diam <= -20:
        print("\nCumple condicion: reduccion >= 20% en ambas metricas")
    else:
        print("\nNo cumple condicion: se requiere reduccion >= 20%")
    
    print(f"\nTiempo ejecucion: {elapsed:.4f}s")
    log("Analisis SETP", f"{mejora_prom:.1f}%/{mejora_diam:.1f}%", elapsed)


def opcion_avl():
    """Información del AVL Tree"""
    t0 = time.perf_counter()
    payload = core.avl_payload()
    elapsed = time.perf_counter() - t0
    
    print("\n=== AVL TREE ===")
    print(f"  Total nodos: {payload['total_nodos']}")
    print(f"  Nodos SETP: {payload['setp_nodos']}")
    print(f"  Balanceado: {payload['balanceado']}")
    print(f"  Inorder: {', '.join(payload['inorder'][:10])}{'...' if len(payload['inorder']) > 10 else ''}")
    print(f"  Tiempo ejecucion: {elapsed:.4f}s")
    log("AVL", f"{payload['total_nodos']} nodos", elapsed)


def opcion_benchmark():
    """Benchmark del sistema"""
    print("\n=== BENCHMARK ===")
    print("Ejecutando pruebas de rendimiento...")
    
    # Benchmark AVL
    t0 = time.perf_counter()
    for _ in range(100):
        core.node_lookup("N07")
    avl_time = (time.perf_counter() - t0) * 1000
    
    # Benchmark smart_route
    t0 = time.perf_counter()
    for _ in range(10):
        core.smart_route("N01", "N08")
    route_time = (time.perf_counter() - t0) * 1000
    
    # Benchmark flujo
    t0 = time.perf_counter()
    flow_network = FlowNetwork(graph)
    flow_network.edmonds_karp("N01", "N08")
    flow_time = (time.perf_counter() - t0) * 1000
    
    print(f"\nResultados:")
    print(f"  AVL (100 busquedas): {avl_time:.2f} ms")
    print(f"  smart_route (10 ejecuciones): {route_time:.2f} ms")
    print(f"  Flujo maximo (1 ejecucion): {flow_time:.2f} ms")
    
    if route_time / 10 < 100:
        print("\n  smart_route cumple < 100 ms por consulta")
    else:
        print("\n  smart_route NO cumple < 100 ms")
    
    log("Benchmark", f"AVL:{avl_time:.0f}ms Ruta:{route_time:.0f}ms Flujo:{flow_time:.0f}ms", 0)


def opcion_bellman_ford():
    """Bellman-Ford con descuento SETP"""
    origen = input("Nodo origen: ")
    if not validar_nodo(origen):
        return
    
    t0 = time.perf_counter()
    solver = BellmanFordSolver(graph)
    rutas = solver.all_routes_from(origen)
    elapsed = time.perf_counter() - t0
    
    if rutas is None:
        print("Error: Ciclo negativo detectado")
        log("Bellman-Ford", "Ciclo negativo", elapsed, origen)
        return
    
    print(f"\nBellman-Ford desde {graph.nodes[origen].nombre}:")
    for r in rutas[:10]:  # Mostrar solo primeras 10
        print(f"  {r['nombre_destino']}: {r['costo']} minutos")
    if len(rutas) > 10:
        print(f"  ... y {len(rutas) - 10} destinos mas")
    
    print(f"\nTiempo ejecucion: {elapsed:.4f}s")
    log("Bellman-Ford", f"{len(rutas)} destinos", elapsed, origen)


# ============================================================
# MENU PRINCIPAL
# ============================================================

def menu():
    while True:
        print("\n" + "=" * 50)
        print("SINCEROUTE CLI - SISTEMA INTEGRADO DE RUTAS")
        print("=" * 50)
        print("1. Buscar nodo por nombre/ID")
        print("2. Ruta minima (Dijkstra normal)")
        print("3. Ruta preferente SETP (Dijkstra con bonus)")
        print("4. Flujo maximo de pasajeros (Edmonds-Karp)")
        print("5. Flujo maximo con boost SETP (+50% capacidad)")
        print("6. Arbol de expansion minima (MST)")
        print("7. Analisis de impacto SETP (comparativo)")
        print("8. Informacion AVL Tree")
        print("9. Bellman-Ford (descuento SETP)")
        print("10. Benchmark del sistema")
        print("11. Generar reporte")
        print("0. Salir")
        print("-" * 50)
        
        op = input("Opcion: ")
        
        try:
            if op == "1":
                opcion_buscar_nodo()
            elif op == "2":
                opcion_ruta_normal()
            elif op == "3":
                opcion_ruta_setp()
            elif op == "4":
                opcion_flujo_maximo()
            elif op == "5":
                opcion_flujo_maximo_setp()
            elif op == "6":
                opcion_mst()
            elif op == "7":
                opcion_analisis_setp()
            elif op == "8":
                opcion_avl()
            elif op == "9":
                opcion_bellman_ford()
            elif op == "10":
                opcion_benchmark()
            elif op == "11":
                guardar_reporte()
            elif op == "0":
                print("Saliendo...")
                break
            else:
                print("Opcion invalida")
        except KeyboardInterrupt:
            print("\nSaliendo...")
            break
        except Exception as e:
            print(f"Error: {e}")


if __name__ == "__main__":
    print("Cargando grafo...")
    print(f"Nodos: {graph.node_count()}")
    print(f"Aristas: {graph.edge_count()}")
    print(f"AVL balanceado: {core.avl.verify_balance()}")
    print("\n" + "=" * 50)
    menu()