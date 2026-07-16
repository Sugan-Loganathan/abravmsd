# -*- coding: utf-8 -*-
from odoo import fields, models


class AccountMove(models.Model):
    _inherit = 'account.move'

    # --- Header block (top-right table: INV# / DATE / JOB# / TRN) ---
    job_number = fields.Char(
        string='Job #',
        help='Internal job reference shown on the printed invoice (e.g. 24-0926).',
    )
    trn_status = fields.Char(
        string='TRN',
        default='Under Regn',
        help='Tax Registration Number, or its status (e.g. "Under Regn") if not yet issued.',
    )

    # --- Order ref / Payment / Project table ---
    order_ref = fields.Char(
        string='Order Reference',
        help='Reference to the signed contract/agreement, e.g. "Agreed contract dt 21.10.2024".',
    )
    payment_schedule = fields.Text(
        string='Payment Schedule',
        help='Free text describing the payment milestones, e.g. '
             '"25% Signing Fee, 25% Design Phase 1, 20% Design Phase 2, '
             '15% Design Phase 3 & 15% Design Phase 4".',
    )
    project_name = fields.Char(
        string='Project',
        help='Name/description of the project this invoice is billed against.',
    )


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    claim_percent = fields.Float(
        string='Claim %',
        digits=(5, 2),
        help='Percentage of the milestone being claimed on this invoice line.',
    )
