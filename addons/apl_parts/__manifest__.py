# Carte d'identité du module : Odoo la lit pour savoir quoi charger et dans quel ordre.
{
    "name": "APL - Pièces auto",
    "summary": "Marques de pièces et informations constructeur sur les articles",
    "version": "1.0.0",
    "author": "Jodrick Mounga Tchamo",
    "category": "Inventory",
    "license": "LGPL-3",
    "depends": ["stock"],               # notre module a besoin du module Inventaire
    "data": [                           # fichiers chargés à l'installation, DANS CET ORDRE
        "security/ir.access.csv",       # 1. les droits d'accès (format Odoo 20 : ir.access)
        "views/part_brand_views.xml",   # 2. écrans des marques + menu
        "views/product_template_views.xml",  # 3. ajouts sur la fiche article
    ],
    "installable": True,
    "application": False,
}
