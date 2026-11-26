"""Couche DOMAIN : les objets du problème.

Ces classes décrivent « de quoi on parle » : une position, un élève, un
scénario, une solution. Elles ne contiennent aucun algorithme et ne savent pas
d'où viennent les données (fichier, base, API). Toutes les autres couches les
utilisent.

Le format JSON correspondant est décrit dans docs/CONTRAT_DONNEES.md.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

SCHOOL = 0  # l'indice 0 est toujours l'école ; les élèves ont les indices 1..N

Matrix = list[list[float]]  # matrice de distances : D[i][j] = distance du point i au point j


@dataclass(frozen=True)
class Position:
    """Une case de la grille : x = colonne, y = ligne."""

    x: int
    y: int


@dataclass(frozen=True)
class Student:
    id: int
    name: str
    position: Position


@dataclass
class Scenario:
    """Un quartier : la grille, ses immeubles, l'école et les maisons des élèves."""

    id: str
    size: int
    school: Position
    students: list[Student]
    obstacles: list[Position] = field(default_factory=list)
    level: int | None = None
    seed: int | None = None

    @property
    def points(self) -> list[Position]:
        """Tous les points à relier, dans l'ordre des indices : école (0), puis élèves (1..N)."""
        return [self.school] + [s.position for s in self.students]

    @classmethod
    def from_dict(cls, data: dict) -> Scenario:
        return cls(
            id=data["id"],
            size=data["size"],
            school=Position(data["school"]["x"], data["school"]["y"]),
            students=[Student(s["id"], s["name"], Position(s["x"], s["y"])) for s in data["students"]],
            obstacles=[Position(x, y) for x, y in data.get("obstacles", [])],
            level=data.get("level"),
            seed=data.get("seed"),
        )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "level": self.level,
            "size": self.size,
            "obstacles": [[p.x, p.y] for p in self.obstacles],
            "school": {"x": self.school.x, "y": self.school.y},
            "students": [{"id": s.id, "name": s.name, "x": s.position.x, "y": s.position.y} for s in self.students],
            "seed": self.seed,
        }


@dataclass
class Distances:
    """Résultat du calcul des plus courts chemins entre tous les points d'un scénario.

    matrix[i][j] : longueur du plus court chemin du point i au point j.
    paths[i][j]  : liste des cases [x, y] de ce chemin (utilisée pour dessiner le trajet).
    """

    matrix: Matrix
    paths: list[list[list[list[int]]]] = field(default_factory=list)


@dataclass
class Step:
    """Une étape d'un algorithme, utilisée par l'interface pour l'animation."""

    order: list[int]
    length: float
    note: str = ""


@dataclass
class Solution:
    """Résultat renvoyé par n'importe quel algorithme TSP."""

    algorithm: str
    order: list[int]             # trajet : commence et finit par l'école, ex. [0, 3, 1, 2, 0]
    length: float
    exact: bool = False          # True si la solution est garantie optimale
    explored: int = 0            # nombre de trajets ou de choix évalués
    time_ms: float = 0.0
    steps: list[Step] = field(default_factory=list)

    def to_dict(self) -> dict:
        return asdict(self)
