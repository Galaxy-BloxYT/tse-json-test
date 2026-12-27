"""Deterministic counting logic for fictional test data only."""
from threading import Lock
import time

TOTAL_ELECTORS = 100_000
SIMULATION_DURATION = 300
FINAL_ABSTENTIONS = 18_000
FINAL_BLANK = 1_640
FINAL_NULL = 2_460
FINAL_LULA = 40_000
FINAL_FLAVIO = TOTAL_ELECTORS - FINAL_ABSTENTIONS - FINAL_BLANK - FINAL_NULL - FINAL_LULA
FINAL_TOTAL_VOTES = TOTAL_ELECTORS - FINAL_ABSTENTIONS
FINAL_COUNTS = (FINAL_LULA, FINAL_FLAVIO, FINAL_BLANK, FINAL_NULL)


def allocate_votes(counted):
    """Split the count monotonically; every vote belongs to one category."""
    if not 0 <= counted <= FINAL_TOTAL_VOTES:
        raise ValueError("counted votes outside simulation range")
    remaining_votes = counted
    remaining_final = FINAL_TOTAL_VOTES
    counts = []
    for final in FINAL_COUNTS[:-1]:
        count = final * remaining_votes // remaining_final
        counts.append(count)
        remaining_votes -= count
        remaining_final -= final
    return (*counts, remaining_votes)


class Simulation:
    """Process-local simulation; elapsed time, not request volume, drives progress."""

    def __init__(self, monotonic=time.monotonic, wall_clock=time.time):
        self._monotonic = monotonic
        self._wall_clock = wall_clock
        self._start = monotonic()
        self._lock = Lock()
        self._request_number = 0

    def snapshot(self):
        with self._lock:
            elapsed = max(0.0, self._monotonic() - self._start)
            total_votes = int(FINAL_TOTAL_VOTES * min(elapsed / SIMULATION_DURATION, 1.0))
            self._request_number += 1
            number = self._request_number
            now = int(self._wall_clock())

        lula_votes, flavio_votes, blank_votes, null_votes = allocate_votes(total_votes)
        valid_votes = lula_votes + flavio_votes
        return {
            "simulation": True,
            "notice": "DADOS FICTÍCIOS — SIMULAÇÃO, NÃO SÃO RESULTADOS DO TSE",
            "requestNumber": number,
            "lastUpdated": now,
            "updateInterval": 0,
            "simulationDuration": SIMULATION_DURATION,
            "totalElectors": TOTAL_ELECTORS,
            "totalVotes": total_votes,
            "validVotes": valid_votes,
            "blankVotes": blank_votes,
            "nullVotes": null_votes,
            "abstentions": FINAL_ABSTENTIONS,
            "turnout": round(total_votes / TOTAL_ELECTORS * 100, 2),
            "countedPercentage": round(total_votes / FINAL_TOTAL_VOTES * 100, 2),
            "candidates": [
                {"name": "Lula", "votes": lula_votes,
                 "percentage": round(lula_votes / valid_votes * 100, 2) if valid_votes else 0},
                {"name": "Flávio Bolsonaro", "votes": flavio_votes,
                 "percentage": round(flavio_votes / valid_votes * 100, 2) if valid_votes else 0},
            ],
        }
