from dateutil.relativedelta import relativedelta

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError
from odoo.tools.float_utils import float_compare, float_is_zero


class EstateProperty(models.Model):
    _name = "estate.property"
    _description = "Estate Property"
    _order = "id desc"
    _inherit = ["mail.thread", "mail.activity.mixin"]

    def _default_date_availability(self):
        return fields.Datetime.now() + relativedelta(months=3)

    name = fields.Char("Title", required=True, tracking=True)
    description = fields.Text()
    postcode = fields.Char()
    date_availability = fields.Date("Available From", copy=False, default=_default_date_availability)
    expected_price = fields.Float(required=True, tracking=True)
    selling_price = fields.Float(readonly=True, copy=False, tracking=True)
    bedrooms = fields.Integer(default=2)
    living_area = fields.Integer("Living Area (sqm)")
    facades = fields.Integer()
    garage = fields.Boolean()
    garden = fields.Boolean()
    garden_area = fields.Integer("Garden Area (sqm)")
    garden_orientation = fields.Selection(
        string="Orientation", selection=[("north", "North"), ("south", "South"), ("east", "East"), ("west", "West")]
    )
    active = fields.Boolean(default=True)
    state = fields.Selection(
        string="Status",
        selection=[
            ("new", "New"),
            ("offer_received", "Offer Received"),
            ("offer_accepted", "Offer Accepted"),
            ("sold", "Sold"),
            ("cancelled", "Cancelled"),
        ],
        required=True,
        copy=False,
        default="new",
        tracking=True,
    )
    property_type_id = fields.Many2one("estate.property.type", string="Property Type")
    buyer = fields.Many2one("res.partner", copy=False, tracking=True)
    salesperson_id = fields.Many2one("res.users", string="Salesman", default=lambda self: self.env.user)
    tag_ids = fields.Many2many("estate.property.tag", string="Tags")
    offer_ids = fields.One2many("estate.property.offer", "property_id", string="Offers")
    total_area = fields.Integer(string="Total Area (sqm)", compute="_compute_total_area")
    best_price = fields.Float("Best Offer", compute="_compute_best_price")
    company_id = fields.Many2one(
        "res.company",
        string="Company",
        required=True,
        default=lambda self: self.env.company,
    )

    _check_expected_price = models.Constraint(
        "CHECK(expected_price >= 0)", "The expected price must be strictly positive"
    )

    @api.depends("living_area", "garden_area")
    def _compute_total_area(self):
        self.total_area = self.living_area + self.garden_area

    @api.depends("offer_ids")
    def _compute_best_price(self):
        best = 0
        for rec in self.offer_ids:
            if rec.price > best:
                best = rec.price

        self.best_price = best

    @api.onchange("garden")
    def _onchange_garden(self):
        if self.garden:
            self.garden_area = 10
            self.garden_orientation = "north"
        else:
            self.garden_area = None
            self.garden_orientation = None

    @api.constrains("selling_price")
    def _check_selling_price(self):
        for rec in self:
            if float_is_zero(rec.selling_price, precision_digits=2):
                continue

            if (
                float_compare(
                    rec.selling_price,
                    rec.expected_price * 0.9,
                    precision_digits=2,
                )
                < 0
            ):
                raise ValidationError(
                    _(
                        "The selling price must be at least 90% of the expected price. "
                        "You must reduce the expected price if you want to accept this."
                    )
                )

    @api.ondelete(at_uninstall=False)
    def _unlink_if_new_or_cancelled(self):
        for rec in self:
            if rec.state not in ("new", "cancelled"):
                raise UserError(_("Only new and cancelled properties can be deleted"))

    def action_do_sold_property(self):
        for rec in self:
            if rec.state == "cancelled":
                raise UserError(_("Cancelled property cannot be sold."))
            rec.state = "sold"
            return True

    def action_do_cancel_property(self):
        for rec in self:
            if rec.state == "sold":
                raise UserError(_("Sold property cannot be cancelled"))
            rec.state = "cancelled"
            return True
