# -*- coding: utf-8 -*-
from odoo import fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    invoice_stamp_image = fields.Binary(
        string='Invoice Stamp/Seal',
        help='Round company stamp image printed above the company name on invoices.',
    )
