from odoo import models, fields, api

class EstatePropertyType(models.Model):
    _name = 'estate.property.type'
    _description = 'Property Type'
    _order = "name"
    sequence = fields.Integer(default=1)

    name = fields.Char(required=True)


    _name_uniq = models.Constraint(
        'unique(name)',
        'A property with the same name  already exists .',
    )
    property_ids = fields.One2many(
        'estate.property',
        'property_type_id',
        string='Properties'
    )
    offer_count = fields.Integer(compute="_compute_offer_count")

    @api.depends("property_ids.offer_ids")
    def _compute_offer_count(self):
        for record in self:
            record.offer_count = len(record.mapped("property_ids.offer_ids"))

    def action_view_offers(self):
        self.ensure_one()

        return {
            'name': 'Offers',
            'type': 'ir.actions.act_window',
            'res_model': 'estate.property.offer',
            'view_mode': 'list,form',
            'domain': [('property_id.property_type_id', '=', self.id)],
            'target': 'current',
        }
