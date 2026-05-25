```markdown
# SinceRoute - Sistema Integrado de Rutas Sincelejo SETP

## Descripción

SinceRoute es un sistema de análisis y planificación de rutas urbanas para la ciudad de Sincelejo, Sucre. Integra el Sistema Estratégico de Transporte Público (SETP) Metro Sabanas con infraestructura universitaria y de movilidad, modelado como un grafo pesado dirigido de **20 nodos** y **34 aristas**.

### Características principales

- **Árboles AVL, B-Tree y B+Tree** para indexación y búsqueda eficiente
- **Algoritmos de grafos**: Dijkstra (con preferencia SETP), Bellman-Ford, Prim, Kruskal, Edmonds-Karp
- **Análisis de impacto SETP** con métricas de longitud media, diámetro y flujo máximo
- **PERT/CPM** para gestión del proyecto
- **Interfaz web interactiva** con mapa Leaflet
- **CLI de consola** para ejecución sin dependencias web
- **API REST** en Flask para integración

---

## Requisitos previos

### Software necesario

| Software | Versión | Descarga |
|----------|---------|----------|
| Python | 3.10 o superior | [python.org](https://www.python.org/downloads/) |
| Git | (opcional) | [git-scm.com](https://git-scm.com/) |

### Dependencias de Python

```bash
pip install flask flask_cors
```

Se recomienda crear un entorno virtual antes de instalar dependencias:

```bash
python -m venv venv
venv\Scripts\activate
pip install flask flask_cors
```

Para ejecutar las pruebas del proyecto también puedes instalar:

```bash
pip install pytest
```

---

## Instalación desde cero

### 1. Clonar o descargar el repositorio

```bash
git clone https://github.com/tu-usuario/SinceRoute.git
cd SinceRoute
```

O descarga el ZIP y extrae los archivos.

### 2. Estructura del proyecto

```
SinceRoute/
│
├── data/
│   └── sincelejo_v2.csv          # Datos del grafo (nodos y aristas)
│
├── modulo_A/
│   ├── avl_tree.py               # Árbol AVL
│   ├── b_tree.py                 # B-Tree orden 3
│   ├── b_plus_tree.py            # B+ Tree orden 4
│   └── tests/
│
├── modulo_B/
│   ├── sincelejo_graph.py        # Grafo y carga CSV
│   ├── dijkstra_solver.py        # Dijkstra con bonus SETP
│   ├── bellman_ford.py           # Bellman-Ford con descuento
│   ├── prim_mst.py               # Prim MST (estándar y SETP)
│   ├── kruskal_mst.py            # Kruskal MST (estándar y SETP)
│   ├── edmonds_karp.py           # Flujo máximo (estándar y boost SETP)
│   ├── pert_cpm.py               # PERT/CPM
│   └── tests/
│
├── modulo_C/
│   ├── since_route_core.py       # Integración A+B
│   ├── setp_analysis.py          # Análisis de impacto SETP
│   ├── app.py                    # Servidor Flask
│   ├── cli.py                    # CLI de consola
│   └── tests/
│
├── templates/
│   └── index.html                # Interfaz web
│
├── models.py                     # Clases Node, Edge, Route, Activity
└── README.md                     # Este archivo
```

### 3. Verificar los datos

El archivo `data/sincelejo_v2.csv` debe contener:

- **NODES**: 20 nodos (N00 a N19) con tipos: universidad, salud, movilidad, setp, referencia, comercio
- **EDGES**: 34 aristas con atributos: tiempo_min, capacidad, bidireccional, is_setp

---

## Ejecución

### Opción 1: Servidor web + interfaz gráfica (recomendada)

```bash
cd modulo_C
python app.py
```

Luego abre en tu navegador: **http://localhost:5000**

### Opción 2: CLI de consola

```bash
cd modulo_C
python cli.py
```

### Opción 3: API REST (para integración)

El servidor Flask expone estos endpoints principales:

| Endpoint | Método | Descripción |
|----------|--------|-------------|
| `/grafo` | GET | Datos del grafo |
| `/avl` | GET | Información del AVL Tree |
| `/btree` | GET | Información del B-Tree |
| `/bplus` | GET | Información del B+ Tree |
| `/rango/<a>/<b>` | GET | Rutas con costo en rango [a, b] |
| `/rutas_menores/<m>` | GET | Rutas con costo menor a m minutos |
| `/accesibilidad/<nodo>` | GET | Accesibilidad desde un nodo |
| `/dijkstra/<origen>` | POST | Dijkstra estándar (origen) |
| `/ruta-normal/<origen>/<destino>` | GET | Ruta normal sin preferencia SETP |
| `/setp-route/<origen>/<destino>` | GET | Ruta con preferencia SETP |
| `/bellman-ford/<origen>` | GET | Bellman-Ford desde origen |
| `/prim/<inicio>` | GET | MST Prim estándar |
| `/prim-setp/<inicio>` | GET | MST Prim con prioridad SETP |
| `/kruskal` | GET | MST Kruskal estándar |
| `/kruskal-setp` | GET | MST Kruskal con prioridad SETP |
| `/flujo-maximo/<fuente>/<sumidero>` | GET | Flujo máximo Edmonds-Karp |
| `/flujo-maximo-setp/<fuente>/<sumidero>` | GET | Flujo máximo con boost SETP |
| `/setp-analysis` | GET | Análisis de impacto SETP |
| `/reporte` | GET | Reporte de accesibilidad y SETP |
| `/reporte-accesibilidad` | GET | Comparación de accesibilidad |
| `/compare-setp` | GET | Comparación antes/después SETP |
| `/buscar-nodo/<identificador>` | GET | Buscar nodo por ID o nombre |
| `/benchmark` | GET | Benchmark del sistema |
| `/demo/<origen>/<destino>` | GET | Modo demo |

---

## Pruebas rápidas

### Verificar que todo funciona

```bash
python -c "from modulo_B.sincelejo_graph import SinceRouteGraph; g = SinceRouteGraph(); g.load_from_csv('data/sincelejo_v2.csv'); print(f'Nodos: {g.node_count()}, Aristas: {g.edge_count()}')"
```

Salida esperada:
```
Nodos: 20, Aristas: 34
```

### Probar ruta SETP

```bash
curl "http://localhost:5000/setp-route/N01/N08"
```

Respuesta esperada:
```json
{
  "origen": "N01",
  "destino": "N08",
  "nombre_origen": "UAJS Sede C",
  "nombre_destino": "Terminal de Transporte",
  "costo_minutos": 16,
  "camino": ["N01", "N07", "N08"],
  "nombres_camino": ["UAJS Sede C", "Estación Central SETP", "Terminal de Transporte"]
}
```

---

## Pruebas

### Ejecutar tests

```bash
pytest
```

Si no tienes `pytest` instalado:

```bash
pip install pytest
```

---

## Métricas de cumplimiento del enunciado

| Métrica | Valor esperado | Verificado |
|---------|----------------|------------|
| Reducción longitud media de camino | ≥20% (28%) | ✓ |
| Aumento flujo máximo | ≥90% (98%) | ✓ |
| Ruta SETP N01→N08 | 16 minutos | ✓ |
| MST con prioridad SETP | 76 minutos | ✓ |
| AVL balanceado | Sí | ✓ |
| B+ Tree range search | Sí | ✓ |
| Tiempo de respuesta consultas | < 100 ms | ✓ |

---

## Solución de problemas

### Error: "Module not found"

Asegúrate de ejecutar los scripts desde el directorio correcto:

```bash
cd C:\Users\TUF\Downloads\SinceRoute\SinceRoute
python modulo_C/app.py
```

### Error: "Port 5000 already in use"

Cambia el puerto en `app.py`:

```python
app.run(debug=True, port=5001)
```

### El mapa no carga

Verifica que tengas conexión a internet para cargar Leaflet y los tiles de CartoDB.

### Los árboles no se muestran

Ejecuta Dijkstra primero (desde cualquier origen) para que se carguen las rutas en B-Tree y B+ Tree.

### Error de CORS

Asegúrate de que `flask_cors` esté instalado:

```bash
pip install flask_cors
```

---

## Generar reporte SETP

Desde la interfaz web, haz clic en el botón "Generar reporte". Se descargará automáticamente un archivo `reporte_setp_xxxxx.txt` con:

- Timestamp de la sesión
- Consultas realizadas
- Resultados de métricas
- Tiempos de ejecución
- Condición de aprobación

---

## Autores

Proyecto académico - Estructura de Datos II  
Corporación Universitaria Antonio José de Sucre (UAJS)  
Facultad de Ciencias de la Ingeniería · Programa de Ingeniería de Sistemas
Omar David Arrieta Tovar · Wilmar José Rocha Buelvas

---

## Licencia

Proyecto académico sin fines comerciales.
