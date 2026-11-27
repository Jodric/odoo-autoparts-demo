"""Couche 7b : de l'e-mail d'un garage à un DEVIS dans Odoo, grâce à l'IA.

1. On lit l'e-mail du garage (texte libre).
2. Un LLM (Claude) en extrait une commande structurée en JSON.
   Sans clé Anthropic, une extraction simple par expressions régulières prend le relais.
3. Via l'API JSON-2, on retrouve le client et les articles, puis on crée un DEVIS.
   Le devis n'est PAS confirmé : un humain le vérifie avant (l'IA propose, l'humain valide).
"""
import html
import json
import re
from pathlib import Path

from odoo_api import CONFIG, call

email = (Path(__file__).parent / "email_garage.txt").read_text(encoding="utf-8")


def extraire_avec_ia(texte):
    import anthropic
    client = anthropic.Anthropic(api_key=CONFIG["ANTHROPIC_API_KEY"])
    consigne = (
        "Tu reçois l'e-mail d'un garage client d'un distributeur de pièces auto. "
        "Extrais la commande et réponds UNIQUEMENT avec un JSON de la forme "
        '{"client": "nom du garage", "lignes": [{"reference": "FRN-001", "quantite": 6}]}. '
        "Les références ont le format AAA-000. N'invente aucune ligne.\n\nE-mail :\n" + texte
    )
    reponse = client.messages.create(
        model="claude-haiku-5-5",
        max_tokens=2000,
        messages=[{"role": "user", "content": consigne}],
    )
    # La réponse peut contenir plusieurs blocs (ex. un bloc de "réflexion" avant le texte) :
    # on prend le premier bloc de type "text".
    texte_ia = next(bloc.text for bloc in reponse.content if bloc.type == "text")
    brut = texte_ia.strip().removeprefix("```json").removesuffix("```").strip()
    return json.loads(brut)


def extraire_sans_ia(texte):
    nombres = {"un": 1, "une": 1, "deux": 2, "trois": 3}
    lignes = []
    for qte, ref in re.findall(r"(\d+|une?|deux|trois)\s[^\n,;]*?\b([A-Z]{3}-\d{3})", texte, re.I):
        lignes.append({"reference": ref.upper(), "quantite": int(nombres.get(qte.lower(), qte))})
    garage = re.search(r"Garage\s+\w+", texte)
    return {"client": garage.group(0) if garage else "", "lignes": lignes}


commande = extraire_avec_ia(email) if CONFIG.get("ANTHROPIC_API_KEY") else extraire_sans_ia(email)
mode = "IA (Claude)" if CONFIG.get("ANTHROPIC_API_KEY") else "sans IA (regex)"
print(f"Commande extraite - {mode} :\n{json.dumps(commande, indent=2, ensure_ascii=False)}\n")

# Le client
# On cherche par nom, en préférant une société si plusieurs fiches correspondent
clients = call("res.partner", "search_read",
               domain=[["name", "ilike", commande["client"]]],
               fields=["id", "name", "is_company"], order="is_company desc, id", limit=1)
if not clients:
    raise SystemExit(f"Client introuvable dans Odoo : {commande['client']}")
client = clients[0]

# Les lignes : on retrouve chaque article par sa référence interne
lignes_odoo, problemes = [], []
for ligne in commande["lignes"]:
    articles = call("product.product", "search_read",
                    domain=[["default_code", "=", ligne["reference"]]], fields=["id"], limit=1)
    if articles:
        # [0, 0, {...}] = "crée cette ligne" (commande ORM pour un champ One2many)
        lignes_odoo.append([0, 0, {"product_id": articles[0]["id"],
                                   "product_uom_qty": ligne["quantite"]}])
    else:
        problemes.append(ligne["reference"])

# Création du devis (brouillon)
devis_id = call("sale.order", "create", vals_list=[{
    "partner_id": client["id"],
    "order_line": lignes_odoo,
}])[0]

# Trace dans l'historique du devis : l'e-mail d'origine + ce qui n'a pas été reconnu
# html.escape : le texte de l'e-mail vient de l'extérieur, on neutralise toute balise qu'il contiendrait
note = "<p><b>Devis créé automatiquement depuis l'e-mail du client.</b></p><pre>" + html.escape(email) + "</pre>"
if problemes:
    note += f"<p>Références introuvables, à vérifier : {html.escape(', '.join(problemes))}</p>"
# body_is_html=True : on dit à Odoo que NOTRE texte est du HTML voulu (sinon il l'échappe par sécurité)
call("sale.order", "message_post", ids=[devis_id], body=note, body_is_html=True)

devis = call("sale.order", "read", ids=[devis_id], fields=["name", "amount_untaxed", "amount_total"])[0]
print(f"Devis {devis['name']} créé pour {client['name']} : "
      f"{devis['amount_untaxed']:.2f} € HT / {devis['amount_total']:.2f} € TTC (à vérifier puis confirmer)")
