"""Recherche du plus court chemin sur la grille : BFS et A* — porteuse : Ihssane Fouah.

Modélisation : chaque case libre de la grille est un nœud du graphe ; deux cases
voisines (haut, bas, gauche, droite) sont reliées par une arête de coût 1. Les
immeubles (obstacles) ne sont pas des nœuds.

BFS (parcours en largeur, recherche non informée) : explore les cases par
« vagues » de distance croissante depuis le départ. Comme toutes les arêtes
coûtent 1, la première fois qu'on atteint l'arrivée, c'est par un plus court
chemin. Complexité O(cases) ; il explore dans toutes les directions.

A* (recherche informée) : choisit d'abord la case qui minimise f = g + h, où
g = distance déjà parcourue et h = estimation de la distance restante. Ici h est
la distance de Manhattan |dx| + |dy| : elle ne surestime jamais la vraie distance
(on ne peut pas aller plus vite qu'en ligne droite sans obstacle), donc A* trouve
lui aussi un plus court chemin, en explorant en général beaucoup moins de cases
que BFS, car il « vise » l'arrivée.

distance_matrix() lance A* (ou BFS) entre toutes les paires de points (école et
maisons) : c'est la matrice D[i][j] dont partent tous les algorithmes du TSP.
"""

from __future__ import annotations

import heapq
import math
from collections import deque
from dataclasses import dataclass

Cell = tuple[int, int]

# Ordre fixe des voisins : les résultats sont toujours les mêmes pour une même grille
MOVES = ((1, 0), (0, 1), (-1, 0), (0, -1))   # droite, bas, gauche, haut


@dataclass
class PathResult:
    """Résultat d'une recherche de chemin."""

    path: list[Cell] | None   # cases du départ à l'arrivée, ou None si inaccessible
    explored: int             # nombre de cases sorties de la file (« développées »)

    @property
    def length(self) -> float:
        return len(self.path) - 1 if self.path else math.inf


def neighbors(cell: Cell, size: int, blocked: set[Cell]) -> list[Cell]:
    """Cases voisines accessibles : dans la grille et pas sur un immeuble."""
    x, y = cell
    result = []
    for dx, dy in MOVES:
        nx, ny = x + dx, y + dy
        if 0 <= nx < size and 0 <= ny < size and (nx, ny) not in blocked:
            result.append((nx, ny))
    return result


def manhattan(a: Cell, b: Cell) -> int:
    """Heuristique de A* : nombre minimal de pas sans obstacle entre a et b."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _rebuild(came_from: dict[Cell, Cell | None], goal: Cell) -> list[Cell]:
    """Remonte les parents depuis l'arrivée pour reconstruire le chemin."""
    path = [goal]
    while came_from[path[-1]] is not None:
        path.append(came_from[path[-1]])
    path.reverse()
    return path


def bfs(start: Cell, goal: Cell, size: int, blocked: set[Cell]) -> PathResult:
    """Plus court chemin par parcours en largeur."""
    came_from: dict[Cell, Cell | None] = {start: None}
    queue = deque([start])
    explored = 0
    while queue:
        cell = queue.popleft()
        explored += 1
        if cell == goal:
            return PathResult(_rebuild(came_from, goal), explored)
        for nxt in neighbors(cell, size, blocked):
            if nxt not in came_from:
                came_from[nxt] = cell
                queue.append(nxt)
    return PathResult(None, explored)


def astar(start: Cell, goal: Cell, size: int, blocked: set[Cell]) -> PathResult:
    """Plus court chemin par A* avec l'heuristique de Manhattan."""
    came_from: dict[Cell, Cell | None] = {start: None}
    g = {start: 0}
    # File de priorité : (f, h, numéro d'arrivée, case). h et le numéro départagent les égalités.
    counter = 0
    frontier = [(manhattan(start, goal), manhattan(start, goal), counter, start)]
    closed: set[Cell] = set()
    explored = 0
    while frontier:
        _, _, _, cell = heapq.heappop(frontier)
        if cell in closed:
            continue                       # ancienne entrée, déjà traitée avec un meilleur g
        closed.add(cell)
        explored += 1
        if cell == goal:
            return PathResult(_rebuild(came_from, goal), explored)
        for nxt in neighbors(cell, size, blocked):
            new_g = g[cell] + 1
            if new_g < g.get(nxt, math.inf):
                g[nxt] = new_g
                came_from[nxt] = cell
                h = manhattan(nxt, goal)
                counter += 1
                heapq.heappush(frontier, (new_g + h, h, counter, nxt))
    return PathResult(None, explored)


SEARCHES = {"bfs": bfs, "astar": astar}


def scenario_points(scenario: dict) -> list[Cell]:
    """Points à relier, dans l'ordre des indices : école (0), puis élèves (1..N)."""
    school = (scenario["school"]["x"], scenario["school"]["y"])
    return [school] + [(s["x"], s["y"]) for s in scenario["students"]]


def distance_matrix(scenario: dict, method: str = "astar") -> dict:
    """Calcule la matrice des plus courts chemins entre tous les points d'un scénario.

    Renvoie {"matrix", "paths", "explored"} :
    - matrix[i][j] : longueur du plus court chemin du point i au point j (inf si inaccessible) ;
    - paths[i][j]  : liste des cases [x, y] de ce chemin (vide si inaccessible) ;
    - explored     : nombre total de cases développées, pour comparer BFS et A*.

    La grille étant non orientée, le chemin de j à i est celui de i à j à l'envers :
    on ne lance donc qu'une recherche par paire.
    """
    search = SEARCHES[method]
    size = scenario["size"]
    blocked = {tuple(c) for c in scenario.get("obstacles", [])}
    points = scenario_points(scenario)
    n = len(points)

    matrix: list[list[float]] = [[0] * n for _ in range(n)]
    paths: list[list[list[list[int]]]] = [[[list(points[i])] if i == j else [] for j in range(n)] for i in range(n)]
    explored = 0
    for i in range(n):
        for j in range(i + 1, n):
            result = search(points[i], points[j], size, blocked)
            explored += result.explored
            matrix[i][j] = matrix[j][i] = result.length
            if result.path:
                paths[i][j] = [list(c) for c in result.path]
                paths[j][i] = [list(c) for c in reversed(result.path)]
    return {"matrix": matrix, "paths": paths, "explored": explored}
