from datetime import date, timedelta
from odoo import models, fields, api,Command
from odoo.addons.test_convert.tests.test_env import record
from odoo.exceptions import UserError
from odoo.exceptions import ValidationError
from odoo.tools import float_compare


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Real Estate Property"
    _order = "id desc"


    name = fields.Char(required=True)

    image_1920 = fields.Image(string="property image")

    description = fields.Text(string="Property Description")
    postcode = fields.Char()
    date_availability = fields.Date(
        default=lambda self: date.today() + timedelta(days=90),
        copy=False
    )
#---------------------------------------------------------------------

    expected_price = fields.Float(string='expected_price',required=True)

    @api.constrains('expected_price')
    def _check_price(self):
        for record in self:
            if record.expected_price <= 0:
                raise ValidationError("Offer expected_price must be greater than 0")

#--------------------------------------------------------------------------

    selling_price = fields.Float(string='Selling Price', required=True, readonly=True)
    @api.constrains('selling_price', 'expected_price')
    def _check_selling_price(self):
        for record in self:

            if record.selling_price == 0:
                continue

            min_price = record.expected_price * 0.9

            if float_compare(record.selling_price, min_price, precision_digits=2) < 0:
                raise ValidationError(
                    "Selling price cannot be lower than 90% of the expected price."
                )

 # ---------------------------------------------------------------------

    best_price = fields.Float(
        compute="_compute_best_price",required=True
    )

    @api.depends("offer_ids.price")
    def _compute_best_price(self):
        for record in self:
            if record.offer_ids:
                record.best_price = max(record.offer_ids.mapped("price"))
            else:
                record.best_price = 0.0
#--------------------------------------------------------------------------
    enable_sale_o = fields.Boolean()
    bedrooms = fields.Integer(default=2)
    living_area = fields.Integer()
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer()
    garden_orientation = fields.Selection([
        ('north', 'North'),
        ('south', 'South'),
        ('east', 'East'),
        ('west', 'West'),
    ])

# ---------------------------------------------------------------------

    total_area = fields.Float(string="total_area(sqm)",
        compute="_compute_total_area"
    )

    @api.depends("living_area", "garden_area", "garden")
    def _compute_total_area(self):
        for record in self:

            if record.garden:
                record.total_area = record.living_area + record.garden_area
            else:
                record.total_area = record.living_area

    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden:
            self.update({'garden_area': 10, 'garden_orientation': 'north'})
        else:
            self.update({'garden_area': 0, 'garden_orientation': False})

    # ---------------------------------------------------------------------

    active = fields.Boolean(default=True)


    state = fields.Selection([
        ('new', 'New'),
        ('offer_received', 'Offer Received'),
        ('accepted', 'Accepted'),
        ('sold', 'Sold'),
        ('cancelled', 'Cancelled'),
    ], default='new', required=True, copy=False)

    def action_sold(self):
        for record in self:
            if record.state == 'cancelled' and record.expected_price <= 0 :
                raise UserError("Canceled properties cannot be sold.")
            elif record.selling_price <= 0:
                raise UserError("Add minimum one offer")
            record.state = 'sold'
            product = self.env['product.product'].create({
                'name' : record.name,
            })

            sale_order = self.env['sale.order'].create({
                'partner_id': self.buyer_id.id,
                'order_line': [Command.create({
                    'product_id': product.id,
                    'name': record.name,
                    'product_uom_qty': 1,
                    'price_unit': record.selling_price,
                }), ]
            })
            sale_order.action_confirm()

        return True

    def action_cancel(self):
        for record in self:
            if record.state == 'sold':
                raise UserError("Sold properties cannot be canceled.")
            record.state = 'cancelled'
        return True

#---------------------------------------------------------------------
    property_type_id = fields.Many2one(
        'estate.property.type',
        string='Property Type',required=True
    )

    buyer_id = fields.Many2one(
        'res.partner',
        string='Buyer',
        copy=False
    )

    salesperson_id = fields.Many2one(
        'res.users',
        string='Salesperson',
        default=lambda self: self.env.user
    )

    offer_ids = fields.One2many(
        'estate.property.offer',
        'property_id',
        string='Offers',required=True
    )


    tag_ids = fields.Many2many(
        'estate.property.tag',
        string='Tags',required=True
    )

    @api.ondelete(at_uninstall=False)
    def _check_property_delete(self):
        for record in self:
            if record.state not in ('new', 'cancelled'):
                raise UserError("You cannot delete a property that is not New or Cancelled.")
#------------------------------------------------------------------------
    def action_more_info(self):
        return {
            "type": "ir.actions.act_window",
            'name': 'kaka',
            'res_model':'sale.order',
            'view_mode':'list,form'

        }

#------------------------------------------------------------------------
    sale_order_id = fields.Many2one(
        'sale.order',
        string="Sale Order"
    )

    def action_customer_sales_details(self):
        partner = self.buyer_id

        sale_orders = self.env['sale.order'].search([
                ('partner_id', '=', partner.id),
                ('state', 'in', ['sale', 'done'])
            ])

        order_count = len(sale_orders)
        country_name = partner.country_id.name
        currency = partner.currency_id.name
        total_price = 0
        for order in sale_orders:
            total_price += order.amount_total

        product_qty = {}
        for order in sale_orders:
            for line in order.order_line:
                if not line.product_id:
                    continue
                name = line.product_id.display_name
                if name not in product_qty:
                    product_qty[name] = 0.0
                product_qty[name] += line.product_uom_qty

        if product_qty:
            highest = max(product_qty, key=product_qty.get)
            least = min(product_qty, key=product_qty.get)
        else:
            highest = least = 'N/A'

        print(f"Customer: {partner.name}\n" f"Country: {country_name}\n" f"Orders: {order_count}\n"  f"Currency: {currency}\n" f"Total Amount: {total_price}\n"  f"Highest: {highest}\n" f"Least: {least}")
        for product_name, qty in product_qty.items():
            print(f"Product: {product_name}\nQuantity: {qty}\n")




