from odoo import api, fields, models
from odoo.exceptions import ValidationError


class PartBrand(models.Model):
    """NOUVEAU modèle : Odoo crée tout seul la table SQL apl_part_brand."""

    _name = "apl.part.brand"          # nom technique du modèle (et de la table, avec _)
    _description = "Marque de pièces"
    _order = "name"                   # tri par défaut

    name = fields.Char(string="Marque", required=True)
    country_id = fields.Many2one("res.country", string="Pays d'origine")
    product_ids = fields.One2many("product.template", "brand_id", string="Articles")
    product_count = fields.Integer(string="Nombre d'articles", compute="_compute_product_count")

    @api.depends("product_ids")
    def _compute_product_count(self):
        # champ CALCULÉ : pas stocké en base, recalculé à l'affichage
        for brand in self:
            brand.product_count = len(brand.product_ids)

    @api.constrains("name")
    def _check_unique_name(self):
        # CONTRAINTE : bloque l'enregistrement si la marque existe déjà
        for brand in self:
            doublon = self.search([("name", "=ilike", brand.name), ("id", "!=", brand.id)], limit=1)
            if doublon:
                raise ValidationError(f"La marque « {brand.name} » existe déjà.")
