from odoo import Command, models



class EstateProperty(models.Model):
    _inherit = "estate.property"
    

    def action_do_sold_property(self):
        res = super().action_do_sold_property()
        journal = self.env["account.journal"].search([("type", "=", "sale")], limit=1)
        for prop in self:
            self.env["account.move"].create(
                {
                    "partner_id": prop.buyer.id,
                    "move_type": "out_invoice",
                    "journal_id": journal.id,
                    "invoice_line_ids": [
                        Command.create(
                            {
                                "name": prop.name,
                                "quantity": 1.0,
                                "price_unit": prop.selling_price * 0.06,
                            }
                        ),
                        Command.create(
                            {
                                "name": "Admisitrative fees",
                                "quantity": 1.0,
                                "price_unit": 100.0
                            }
                        )
                    ]

                }
            )
        return res


