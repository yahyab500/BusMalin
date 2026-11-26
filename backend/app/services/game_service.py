"""Couche SERVICES : une partie du joueur (évaluer son trajet, enregistrer son score).

Le score est TOUJOURS recalculé ici, côté serveur, à partir de l'ordre de
passage choisi par le joueur : on ne fait jamais confiance à un score envoyé
par l'interface (sinon n'importe qui pourrait s'attribuer 1 000 points).
"""

from __future__ import annotations

import re

from app.algorithms.tour import is_valid_tour, n_students, tour_length
from app.domain.models import Score
from app.repositories.score_repository import ScoreRepository
from app.services.solver_service import SolverService

# Score minimal pour obtenir 3, 2 puis 1 étoile
STAR_THRESHOLDS = ((100, 3), (90, 2), (75, 1))

# Pseudo : 2 à 20 caractères, lettres (accents compris), chiffres, espaces, « - » et « _ »
PSEUDO_PATTERN = re.compile(r"^[\w\- ]{2,20}$")


def stars_for(score: int) -> int:
    return next((stars for threshold, stars in STAR_THRESHOLDS if score >= threshold), 0)


def message_for(score: int, difference: float, ai_exact: bool) -> str:
    if score > 100:
        return "Incroyable : ton trajet est plus court que le meilleur trajet trouvé par l'IA !"
    if score == 100 and ai_exact:
        return "Parfait : c'est le trajet le plus court possible. Aucun ordre de passage ne fait mieux."
    if score == 100:
        return "Bravo : ton trajet est aussi court que le meilleur trajet de l'IA."
    if score >= 90:
        return f"Très proche ! Il te manque {difference:g} cases pour égaler l'IA."
    if score >= 75:
        return f"Pas mal ! L'IA fait {difference:g} cases de moins. Repère les endroits où ton bus revient sur ses pas."
    return "Ton bus fait de grands détours. Astuce : un bon trajet ne se croise presque jamais."


class GameService:
    def __init__(self, solver_service: SolverService | None = None, score_repository: ScoreRepository | None = None):
        self.solver = solver_service or SolverService()
        self._scores = score_repository

    @property
    def scores(self) -> ScoreRepository:
        # La base n'est ouverte qu'au premier besoin (évaluer un trajet ne l'utilise pas)
        if self._scores is None:
            self._scores = ScoreRepository()
        return self._scores

    def evaluate(self, scenario_id: str, player_order: list[int]) -> dict:
        """Compare le trajet du joueur au meilleur trajet de l'IA."""
        D = self.solver.repository.get_matrix(scenario_id)
        n = n_students(D)
        if not is_valid_tour(player_order, n):
            raise ValueError(
                f"Trajet invalide : il doit partir de l'école (0), passer une seule fois chez chacun "
                f"des {n} élèves, puis revenir à l'école."
            )
        player_length = tour_length(player_order, D)
        ai = self.solver.reference(scenario_id)
        score = round(100 * ai.length / player_length) if player_length else 100
        difference = player_length - ai.length
        return {
            "scenario_id": scenario_id,
            "player_order": list(player_order),
            "player_length": player_length,
            "ai_order": ai.order,
            "ai_length": ai.length,
            "ai_algorithm": ai.algorithm,
            "ai_label": self.solver.label(ai.algorithm),
            "ai_exact": ai.exact,
            "difference": difference,
            "score": score,
            "stars": stars_for(score),
            "message": message_for(score, difference, ai.exact),
        }

    def save_score(self, scenario_id: str, pseudo: str, player_order: list[int]) -> dict:
        """Évalue le trajet, l'enregistre dans le classement et renvoie la place obtenue."""
        pseudo = " ".join(pseudo.split())          # espaces en trop retirés
        if not PSEUDO_PATTERN.fullmatch(pseudo):
            raise ValueError("Pseudo invalide : 2 à 20 caractères (lettres, chiffres, espaces, - ou _).")
        result = self.evaluate(scenario_id, player_order)
        saved = self.scores.add(Score(
            pseudo=pseudo,
            scenario_id=scenario_id,
            score=result["score"],
            stars=result["stars"],
            player_length=result["player_length"],
            ai_length=result["ai_length"],
        ))
        return {"score": saved.to_dict(), "rank": self.scores.rank(saved)}

    def leaderboard(self, scenario_id: str, limit: int = 10) -> list[dict]:
        self.solver.repository.get_scenario(scenario_id)     # lève ScenarioNotFoundError si le niveau n'existe pas
        return [s.to_dict() for s in self.scores.top(scenario_id, limit)]
