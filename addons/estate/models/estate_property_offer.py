from odoo import _, api, fields, models
from odoo.exceptions import UserError
from datetime import timedelta
from odoo.tools.float_utils import float_compare


class EstatePropertyOffer(models.Model):
    _name = "estate.property.offer"
    _description = "Property Offer"
    _order = "price desc"

    price = fields.Float()
    status = fields.Selection(
        selection=[
            ("accepted", "Accepted"),
            ("refused", "Refused")
        ],
        copy=False

    )
    partner_id = fields.Many2one("res.partner", required=True, string="Partner")
    property_id = fields.Many2one("estate.property", required=True)
    validity = fields.Integer(string="Validity (days)", default=7, store=True)
    date_deadline = fields.Date(string="Deadline", compute="_compute_deadline_date", inverse="_inverse_deadline_date", store=True)
    property_type_id = fields.Many2one(
        "estate.property.type",
        related="property_id.property_type_id",
        string="Property Type"
    )

    _check_price = models.Constraint(
        'CHECK(price >= 0)',
        "Offer price must be strictly positive."
    )

    @api.depends("validity", "create_date")
    def _compute_deadline_date(self):
        for rec in self:
            base = rec.create_date.date() if rec.create_date else fields.Date.today()
            rec.date_deadline = base + timedelta(days=rec.validity or 0)

    def _inverse_deadline_date(self):
        for rec in self:
            if not rec.date_deadline:
                rec.validity = 0
                continue
            base = rec.create_date.date() if rec.create_date else fields.Date.today()
            rec.validity = (rec.date_deadline - base).days

    @api.onchange("date_deadline")
    def _onchange_date_deadline(self):
        base = self.create_date.date() if self.create_date else fields.Date.today()
        self.validity = (self.date_deadline - base).days

    def action_accept(self):
        all_offers = self.property_id.offer_ids
        for rec in self:
            if any(offer.status == "accepted" for offer in all_offers):
                raise UserError(_("Two offers cannot be accepted at same time"))
            rec.status = "accepted"
            rec.property_id.buyer = rec.partner_id
            rec.property_id.selling_price = rec.price
            rec.property_id.state = "offer_accepted"
        return True

    def action_refuse(self):
        for rec in self:
            if rec.status == "refused":
                raise UserError(_("This offer already refused."))
            if rec.status == "accepted":
                rec.property_id.selling_price = 0.0
                rec.property_id.buyer = False
                rec.property_id.state = "offer_received" if rec.property_id.offer_ids else "new"
            rec.status = "refused"
        return True

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('property_id') and vals.get("price"):
                prop = self.env["estate.property"].browse(vals['property_id'])

                if prop.offer_ids:
                    max_offer = max(prop.offer_ids.mapped('price'))
                    if float_compare(vals['price'], max_offer, precision_digits=2) < 0:
                        raise UserError(_(
                            "The offer must be higher than %.2f"
                            ) % max_offer)
                prop.state = "offer_received"
        return super().create(vals_list)

