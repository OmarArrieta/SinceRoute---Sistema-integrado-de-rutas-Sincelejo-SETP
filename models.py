from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass
class Node:
    id: str
    nombre: str
    tipo: str
    lat: float
    lon: float
    es_setp: bool = False


@dataclass
class Edge:
    origen: str
    destino: str
    tiempo_min: int
    capacidad: int
    bidireccional: bool
    is_setp: bool


@dataclass
class Route:
    origen: str
    destino: str
    path: List[str]
    costo: int
    es_setp: bool = False


@dataclass
class Activity:
    id: str
    nombre: str
    duracion: int
    predecesores: List[str] = field(default_factory=list)
    early_start: int = 0
    late_start: int = 0
    slack: int = 0
