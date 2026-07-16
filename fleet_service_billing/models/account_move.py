from odoo import models, fields


class AccountMove(models.Model):
    _inherit = 'account.move'

    vehicle_id = fields.Many2one(
        'fleet.vehicle',
        string='Vehicle',
        help='Vehicle this bill relates to. Set automatically on bills generated '
             'by the fleet service-billing cron; can also be set manually.',
    )
