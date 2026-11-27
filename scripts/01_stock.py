"""Couche 7a : LIRE Odoo depuis l'extérieur.
Affiche le stock de chaque article, par emplacement, avec sa marque (champ de notre module)."""
from odoo_api import call

# 1. Les quantités en stock : modèle stock.quant, uniquement les emplacements internes
quants = call(
    "stock.quant", "search_read",
    domain=[["location_id.usage", "=", "internal"], ["quantity", ">", 0]],
    fields=["product_id", "location_id", "quantity"],
)

# 2. Les marques des articles (brand_id vient de notre module apl_parts)
product_ids = sorted({q["product_id"][0] for q in quants})
products = call("product.product", "read", ids=product_ids, fields=["default_code", "brand_id"])
marques = {p["id"]: (p["brand_id"][1] if p["brand_id"] else "-") for p in products}

print(f"{'Article':45} {'Marque':10} {'Emplacement':12} {'Qté':>6}")
print("-" * 77)
for q in sorted(quants, key=lambda q: (q["product_id"][1], q["location_id"][1])):
    print(f"{q['product_id'][1][:45]:45} {marques[q['product_id'][0]]:10} "
          f"{q['location_id'][1]:12} {q['quantity']:>6.0f}")
