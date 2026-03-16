from odoo import models, fields, api
from dateutil.relativedelta import relativedelta
from odoo.exceptions import UserError
from odoo.exceptions import ValidationError


class EstatePropertyOffer(models.Model):
    _name = 'estate.property.offer'
    _description = 'Property Offer'
    _order = "price desc"

    price = fields.Float(string='Price', required=True)
#---------------------------------------------------------------------------------
    status = fields.Selection([
        ('accepted', 'Accepted'),
        ('refused', 'Refused'),
    ], string='Status', copy=False)

    def action_confirm(self):
        for record in self:
            if 'accepted' in record.property_id.offer_ids.mapped('status'):
                raise UserError('only able accept one offer')

            record.status = 'accepted'
            record.property_id.state = 'accepted'
            record.property_id.buyer_id = record.partner_id
            record.property_id.selling_price = record.price



        return True

    def action_refuse(self):
        for record in self:
            record.status = 'refused'
            record.property_id.state = 'new'
            record.property_id.buyer_id = ''
            record.property_id.selling_price = 0.0



        return True
#-------------------------------------------------------------------------------------
    partner_id = fields.Many2one(
        'res.partner',
        string='Buyer',
        required=True
    )

    property_id = fields.Many2one(
        'estate.property',
        string='Property',
        required=True,
        ondelete='cascade'
    )
    validity = fields.Integer(default=7)
    date_deadline = fields.Date(
        compute="_compute_date_deadline",
        inverse="_inverse_date_deadline",
        store=True

    )


    @api.depends("validity")
    def _compute_date_deadline(self):
        for record in self:
            record.date_deadline = fields.Date.today() + relativedelta(days=record.validity)

    def _inverse_date_deadline(self):
        for record in self:
            if record.date_deadline:
                delta = record.date_deadline - fields.Date.today()
                record.validity = delta.days
            else:
                record.validity = 0


    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            property_record = self.env['estate.property'].browse(vals['property_id'])
            vals.get('property_id')
            if property_record:
                if property_record.state=='sold':
                    raise UserError('cannot add offers to a sold property')
                if property_record.state=='cancelled':
                    raise UserError('cannot add offers to a cancelled property')
        return super(EstatePropertyOffer, self).create(vals_list)

    @api.constrains('price')
    def _check_price(self):
        for record in self:
            if record.price <= 0:
                raise ValidationError("Offer price must be greater than 0")

#----------set the best = Offer must be higher than existing offers--------------------------

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            property_record = self.env['estate.property'].browse(vals['property_id'])

            existing_prices = property_record.offer_ids.mapped('price')

            if existing_prices and vals['price'] <= max(existing_prices):
                raise UserError("Offer must be higher than existing offers.")

        offers = super().create(vals_list)

        for offer in offers:
            if offer.property_id.state == 'new':
                offer.property_id.state = 'offer_received'

        return offers
