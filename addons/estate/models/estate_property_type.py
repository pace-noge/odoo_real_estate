from odoo import fields, models


class EstatePropertyType(models.Model):
    _name = "estate.property.type"
    _description = "Type of property"

    name = fields.Char("Type", required=True)
    property_ids = fields.One2many("estate.property", "property_type_id")
    
    _property_type_name_uniq  = models.Constraint(
        'unique (name)',
        'The name must be unique!'
    )

