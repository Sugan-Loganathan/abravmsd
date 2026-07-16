from odoo import models, fields, api
from odoo.exceptions import UserError


class UpdateIncomeAccountWizard(models.TransientModel):
    _name = 'update.income.account.wizard'
    _description = 'Update Income Account on Invoice Lines'

    move_id = fields.Many2one(
        'account.move',
        string='Invoice',
        required=True,
        readonly=True,
    )
    company_id = fields.Many2one(
        related='move_id.company_id',
        string='Company',
        readonly=True,
    )
    income_account_id = fields.Many2one(
        'account.account',
        string='New Income Account',
        required=True,
        domain="[('account_type', 'in', ('income', 'income_other')), "
               "('company_ids', 'in', [company_id])]",
        help="This account will be applied to every product line on the invoice.",
    )

    @api.model
    def default_get(self, fields_list):
        """Pre-fill the invoice from the record the button was clicked on."""
        res = super().default_get(fields_list)
        active_id = self.env.context.get('active_id')
        if active_id and 'move_id' in fields_list:
            res['move_id'] = active_id
        return res

    def action_update_income_account(self):
        """Apply the chosen income account to all product lines on the invoice."""
        self.ensure_one()

        if self.move_id.state != 'draft':
            raise UserError("The income account can only be updated while the invoice is in Draft status.")

        if self.move_id.move_type not in ('out_invoice', 'in_invoice'):
            raise UserError("This action is only available for customer and vendor invoices.")

        # Exclude section/note lines (display_type is set) which have no real account.
        invoice_lines = self.move_id.invoice_line_ids.filtered(lambda l: l.display_type == 'product')
        if not invoice_lines:
            raise UserError("This invoice has no product lines to update.")

        invoice_lines.write({'account_id': self.income_account_id.id})

        return {'type': 'ir.actions.act_window_close'}
