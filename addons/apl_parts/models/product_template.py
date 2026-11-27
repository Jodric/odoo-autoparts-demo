from odoo import fields, models


class ProductTemplate(models.Model):
    """HÉRITAGE : on ne crée pas de modèle, on AJOUTE des champs à l'article existant.
    Odoo ajoute les colonnes dans la table product_template, sans toucher au code d'Odoo."""

    _inherit = "product.template"

    brand_id = fields.Many2one("apl.part.brand", string="Marque")
    oem_ref = fields.Char(string="Référence constructeur (OEM)")
    vehicle_compat = fields.Text(string="Véhicules compatibles")
