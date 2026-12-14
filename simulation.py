"""Simulation de bout en bout : fausses annonces CROUS, vrai filtre, vraie base, vrais messages Telegram.

Cycle 1 : une annonce Dolines + une annonce Cannes apparaissent -> 1 alerte "nouvelle" (Cannes filtrée)
Cycle 2 : l'annonce Dolines disparaît (réservée) -> 0 alerte
Cycle 3 : l'annonce Dolines réapparaît (annulation) -> 1 alerte "de nouveau disponible"
"""

import dataclasses

from crous_monitor import crous, etat, moniteur
from crous_monitor.config import charger_config

DOLINES = crous.Annonce(999001, "[SIMULATION] Studio T1", "Résidence Les Dolines", "Seul(e) : 378 €",
                        "https://trouverunlogement.lescrous.fr", '{"address": "2255 route des Dolines 06560 Valbonne"}')
CANNES = crous.Annonce(999002, "[SIMULATION] Chambre", "Les Clémentines", "Seul(e) : 300 €",
                       "https://trouverunlogement.lescrous.fr", '{"address": "13 boulevard Oxford 06400 Cannes"}')

cycles = [[DOLINES, CANNES], [CANNES], [DOLINES, CANNES]]
attendu = [1, 0, 1]

config = dataclasses.replace(charger_config(), tool_ids=[0])
conn = etat.ouvrir(":memory:")
zones = {s.nom: None for s in config.surveillances}

ok = True
for i, annonces in enumerate(cycles):
    crous.chercher_annonces = lambda zone, tool_id, a=annonces: a
    n = moniteur.executer_cycle(config, conn, zones)
    print(f"Cycle {i + 1} : {n} alerte(s), attendu {attendu[i]}")
    ok = ok and n == attendu[i]

print("SIMULATION OK" if ok else "SIMULATION ECHEC")
raise SystemExit(0 if ok else 1)
