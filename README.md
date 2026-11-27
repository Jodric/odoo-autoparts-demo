# Odoo 20 - Démonstrateur « distributeur de pièces automobiles »

Projet d'apprentissage : reproduire dans **Odoo 20 Community** l'activité d'un distributeur de pièces auto
(deux sites, garages clients, fournisseurs, réapprovisionnement) et parcourir toutes les couches d'Odoo,
de la configuration jusqu'au code Python, à l'API et à l'IA.

## Ce que contient la démo

| Couche | Contenu |
|---|---|
| 0. Architecture | Odoo (Python) + PostgreSQL dans deux conteneurs Docker |
| 1. Société | Société au Luxembourg, EUR, TVA luxembourgeoise (17 %) |
| 2. Inventaire | 2 entrepôts (Cessange, Pontpierre), catégories, articles avec référence interne |
| 3. Achats & réappro | Fournisseurs, règles min/max, route Pontpierre <- Cessange (via transit), achats automatiques |
| 4. Ventes & CRM | Garages clients, liste de prix « Tarif garages » (-15 %), devis > commande > livraison > facture > paiement |
| 5. Automatisation | Règle : commande > 500 EUR -> activité + message (code Python) ; action planifiée du réapprovisionnement |
| 6. Module Python | `addons/apl_parts` : modèle « Marque », champs OEM et véhicules compatibles, héritage de vues, droits `ir.access` (nouveau format Odoo 20) |
| 7. API & IA | `scripts/` : API JSON-2 ; un LLM transforme l'e-mail d'un garage en devis (validation humaine) |

## Lancer la démo

```bash
docker compose up -d
# puis ouvrir http://localhost:8069 et créer une base (pays : Luxembourg, sans données de démo)
```

Module : Applications > Mettre à jour la liste des applications > rechercher `apl` > Activer.

## Scripts (API JSON-2 + IA)

```bash
cd scripts
cp config.example.json config.json   # y mettre la clé API Odoo (et éventuellement la clé Anthropic)
pip install -r requirements.txt
python 01_stock.py                    # lit le stock par emplacement, avec la marque
python 02_commande_ia.py              # e-mail du garage -> devis Odoo
```

`config.json` contient des secrets : il est exclu du dépôt (`.gitignore`).

## Points techniques rencontrés

- **Odoo 20** : `ir.model.access` et `ir.rule` sont remplacés par `ir.access` (`security/ir.access.csv`, colonne `operation` = `crud`).
- **API externe** : JSON-2 (`POST /json/2/<modèle>/<méthode>` + clé API) ; XML-RPC est déprécié.
- **Réponse d'un LLM** : elle peut contenir plusieurs blocs (réflexion, texte) ; on lit le bloc de type `text`.
- **Sécurité** : le contenu d'un e-mail externe est échappé (`html.escape`) avant d'être affiché dans Odoo.
