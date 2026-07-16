import logging

from odoo import models, fields, api

_logger = logging.getLogger(__name__)


class FleetVehicle(models.Model):
    _inherit = 'fleet.vehicle'

    # --- Configuration -----------------------------------------------------
    service_interval_km = fields.Integer(
        string='Service Interval (km)',
        default=10000,
        help='Distance in km that, once exceeded since the last recorded service, '
             'marks this vehicle as needing service.',
    )
    estimated_service_cost = fields.Float(
        string='Estimated Service Cost',
        help='Used as the line amount when an automatic service vendor bill is generated.',
    )
    service_vendor_id = fields.Many2one(
        'res.partner',
        string='Service Vendor',
        domain="[('supplier_rank', '>', 0)]",
        help='Vendor used on the auto-generated vendor bill. The cron skips vehicles '
             'that need service but have no vendor configured (and logs a warning).',
    )

    # --- Tracking ------------------------------------------------------------
    last_service_odometer = fields.Float(
        string='Odometer at Last Service',
        default=0.0,
        copy=False,
        help='Baseline odometer reading used to measure distance since the last service.',
    )
    last_service_date = fields.Date(
        string='Last Service Date',
        copy=False,
    )
    needs_service = fields.Boolean(
        string='Needs Service',
        compute='_compute_needs_service',
        store=True,
        help='True once the odometer has advanced by at least service_interval_km '
             'since last_service_odometer.',
    )

    # --- Related bills ---------------------------------------------------
    pending_service_bill_ids = fields.One2many(
        'account.move', 'vehicle_id',
        string='Service Bills',
    )
    pending_service_bill_count = fields.Integer(
        compute='_compute_pending_service_bill_count',
    )

    @api.depends('odometer', 'last_service_odometer', 'service_interval_km')
    def _compute_needs_service(self):
        for vehicle in self:
            if vehicle.service_interval_km > 0:
                distance_since_service = vehicle.odometer - vehicle.last_service_odometer
                vehicle.needs_service = distance_since_service >= vehicle.service_interval_km
            else:
                vehicle.needs_service = False

    def _compute_pending_service_bill_count(self):
        for vehicle in self:
            vehicle.pending_service_bill_count = len(
                vehicle.pending_service_bill_ids.filtered(lambda m: m.state == 'draft')
            )

    # --- Actions -----------------------------------------------------------
    def action_view_pending_service_bills(self):
        """Open the vendor bills related to this vehicle (smart button)."""
        self.ensure_one()
        action = self.env['ir.actions.act_window']._for_xml_id(
            'account.action_move_in_invoice_type'
        )
        action['domain'] = [('vehicle_id', '=', self.id)]
        action['context'] = {
            'default_move_type': 'in_invoice',
            'default_vehicle_id': self.id,
        }
        return action

    def action_mark_as_serviced(self):
        """Reset the service tracking baseline, log the event on the chatter,
        and remove any pending (draft) auto-generated vendor bill for this vehicle.

        Posted/paid bills are deliberately left untouched — Finance has already
        acted on those, and this button should never delete accounting entries
        that are no longer in draft.
        """
        for vehicle in self:
            today = fields.Date.context_today(vehicle)

            pending_drafts = vehicle.pending_service_bill_ids.filtered(
                lambda m: m.state == 'draft'
            )
            removed_bill_names = pending_drafts.mapped('name') or False
            if pending_drafts:
                pending_drafts.unlink()

            vehicle.write({
                'last_service_odometer': vehicle.odometer,
                'last_service_date': today,
            })

            message = (
                "Vehicle marked as serviced on %s. Odometer baseline reset to %s km."
                % (today, vehicle.odometer)
            )
            if removed_bill_names and removed_bill_names[0]:
                message += " Pending draft bill(s) removed: %s." % ', '.join(removed_bill_names)
            vehicle.message_post(body=message)

        return True

    # --- Cron ----------------------------------------------------------------
    @api.model
    def _cron_generate_service_bills(self):
        """Daily job: for every vehicle needing service without an existing
        pending draft bill, create a draft vendor bill for Finance to review."""
        vehicles = self.search([('needs_service', '=', True)])
        AccountMove = self.env['account.move']
        created, skipped = 0, 0
        for vehicle in vehicles:
            already_pending = vehicle.pending_service_bill_ids.filtered(
                lambda m: m.state == 'draft'
            )
            if already_pending:
                # Avoid spamming Finance with a new draft every day while one
                # is already sitting in their review queue.
                continue
            if not vehicle.service_vendor_id:
                skipped += 1
                _logger.warning(
                    "Fleet Service Billing: skipped vehicle '%s' (id=%s) - "
                    "no service_vendor_id configured.",
                    vehicle.display_name, vehicle.id,
                )
                continue

            try:
                bill = AccountMove.create({
                    'move_type': 'in_invoice',
                    'partner_id': vehicle.service_vendor_id.id,
                    'vehicle_id': vehicle.id,
                    'invoice_origin': vehicle.display_name,
                    'invoice_line_ids': [(0, 0, {
                        'name': 'Scheduled service - %s (interval: %s km)' % (
                            vehicle.display_name, vehicle.service_interval_km),
                        'quantity': 1,
                        'price_unit': vehicle.estimated_service_cost,
                    })],
                })
                created += 1
                vehicle.message_post(
                    body="Automatic service vendor bill %s created (draft) for Finance review."
                         % bill.name
                )
            except Exception:
                skipped += 1
                _logger.exception(
                    "Fleet Service Billing: failed to create vendor bill for "
                    "vehicle '%s' (id=%s).", vehicle.display_name, vehicle.id,
                )

        _logger.info(
            "Fleet Service Billing: cron finished - %s bill(s) created, %s vehicle(s) skipped.",
            created, skipped,
        )
