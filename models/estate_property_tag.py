from odoo import models, fields

class EstatePropertyTag(models.Model):
    _name = 'estate.property.tag'
    _description = 'Property Tag'
    _order = "name"

    name = fields.Char(required=True)
    color = fields.Integer()


    _name_uniq = models.Constraint(
        'unique(name)',
        'A tag with the same name  already exists .',
    )


