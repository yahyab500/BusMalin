from app.algorithms.fairness import fairest_direction, fairness_report, ride_times
from app.algorithms.tour import tour_length
from tests.helpers import line_matrix


def test_temps_a_bord():
    # École en 0, élèves en 1 et 10 : tournée 0 → 1 → 2 → 0
    D = line_matrix([0, 1, 10])
    assert ride_times([0, 1, 2, 0], D) == {1: 9 + 10, 2: 10}
    assert ride_times([0, 2, 1, 0], D) == {2: 9 + 1, 1: 1}


def test_rapport():
    report = fairness_report([0, 1, 2, 0], line_matrix([0, 1, 10]))
    assert report["max"] == 19 and report["longest_student"] == 1 and report["mean"] == 14.5


def test_sens_le_plus_equitable_sans_rallonger():
    D = line_matrix([0, 1, 10])
    fair = fairest_direction([0, 1, 2, 0], D)
    assert fair == [0, 2, 1, 0]                  # on va d'abord chercher l'élève le plus loin
    assert tour_length(fair, D) == tour_length([0, 1, 2, 0], D)


def test_matrice_non_symetrique_jamais_rallongee():
    D = [[0, 1, 9], [9, 0, 1], [1, 9, 0]]        # 0 → 1 → 2 → 0 coûte 3, l'inverse coûte 27
    assert fairest_direction([0, 1, 2, 0], D) == [0, 1, 2, 0]


def test_aucun_eleve():
    assert fairness_report([0, 0], [[0]])["max"] == 0
