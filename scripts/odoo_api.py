"""Petit client pour l'API externe JSON-2 d'Odoo (Odoo 19+).

Chaque appel = un POST sur /json/2/<modèle>/<méthode>, avec une clé API en "bearer".
Les droits sont ceux de l'utilisateur propriétaire de la clé (comme dans l'interface).
"""
import json
from pathlib import Path

import requests

CONFIG = json.loads((Path(__file__).parent / "config.json").read_text(encoding="utf-8"))


def call(model, method, **kwargs):
    """Appelle model.method(**kwargs) sur Odoo et renvoie le résultat JSON."""
    response = requests.post(
        f"{CONFIG['ODOO_URL']}/json/2/{model}/{method}",
        headers={
            "Authorization": f"bearer {CONFIG['ODOO_API_KEY']}",
            "X-Odoo-Database": CONFIG["ODOO_DB"],
            "Content-Type": "application/json; charset=utf-8",
            "User-Agent": "apl-demo-scripts",
        },
        json=kwargs,
        timeout=30,
    )
    if response.status_code >= 400:
        # on affiche le message d'Odoo pour comprendre l'erreur
        raise RuntimeError(f"Erreur Odoo {response.status_code} : {response.text[:800]}")
    return response.json()
