from odoo import fields
from odoo.tests import common, tagged


@tagged('post_install', '-at_install')
class TestFleetServiceBilling(common.TransactionCase):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.vendor = cls.env['res.partner'].create({
            'name': 'Test Garage',
            'supplier_rank': 1,
        })
        model = cls.env['fleet.vehicle.model'].search([], limit=1)
        if not model:
            brand = cls.env['fleet.vehicle.model.brand'].create({'name': 'Test Brand'})
            model = cls.env['fleet.vehicle.model'].create({
                'name': 'Test Model',
                'brand_id': brand.id,
            })
        cls.vehicle = cls.env['fleet.vehicle'].create({
            'model_id': model.id,
            'service_interval_km': 10000,
            'estimated_service_cost': 250.0,
            'service_vendor_id': cls.vendor.id,
        })

    def test_needs_service_below_threshold(self):
        self.vehicle.write({'last_service_odometer': 0, 'odometer': 9999})
        self.assertFalse(self.vehicle.needs_service)

    def test_needs_service_at_threshold(self):
        self.vehicle.write({'last_service_odometer': 0, 'odometer': 10000})
        self.assertTrue(self.vehicle.needs_service)

    def test_cron_creates_draft_bill_with_expected_values(self):
        self.vehicle.write({'last_service_odometer': 0, 'odometer': 15000})
        self.env['fleet.vehicle']._cron_generate_service_bills()

        bills = self.env['account.move'].search([('vehicle_id', '=', self.vehicle.id)])
        self.assertEqual(len(bills), 1)
        self.assertEqual(bills.state, 'draft')
        self.assertEqual(bills.move_type, 'in_invoice')
        self.assertEqual(bills.partner_id, self.vendor)
        self.assertEqual(bills.invoice_line_ids.price_unit, 250.0)

    def test_cron_does_not_duplicate_while_draft_pending(self):
        self.vehicle.write({'last_service_odometer': 0, 'odometer': 15000})
        self.env['fleet.vehicle']._cron_generate_service_bills()
        self.env['fleet.vehicle']._cron_generate_service_bills()

        bills = self.env['account.move'].search([('vehicle_id', '=', self.vehicle.id)])
        self.assertEqual(len(bills), 1)

    def test_cron_skips_vehicle_without_vendor(self):
        self.vehicle.service_vendor_id = False
        self.vehicle.write({'last_service_odometer': 0, 'odometer': 15000})
        self.env['fleet.vehicle']._cron_generate_service_bills()

        bills = self.env['account.move'].search([('vehicle_id', '=', self.vehicle.id)])
        self.assertFalse(bills)

    def test_mark_as_serviced_resets_baseline_and_removes_draft_bill(self):
        self.vehicle.write({'last_service_odometer': 0, 'odometer': 15000})
        self.env['fleet.vehicle']._cron_generate_service_bills()
        self.assertTrue(
            self.env['account.move'].search([('vehicle_id', '=', self.vehicle.id)])
        )

        self.vehicle.action_mark_as_serviced()

        self.assertEqual(self.vehicle.last_service_odometer, 15000)
        self.assertFalse(self.vehicle.needs_service)
        self.assertFalse(
            self.env['account.move'].search([('vehicle_id', '=', self.vehicle.id)])
        )

    def test_mark_as_serviced_preserves_posted_bill(self):
        self.vehicle.write({'last_service_odometer': 0, 'odometer': 15000})
        self.env['fleet.vehicle']._cron_generate_service_bills()
        bill = self.env['account.move'].search([('vehicle_id', '=', self.vehicle.id)])
        bill.invoice_date = fields.Date.today()
        bill.action_post()

        self.vehicle.action_mark_as_serviced()

        still_there = self.env['account.move'].search([('vehicle_id', '=', self.vehicle.id)])
        self.assertTrue(still_there)
        self.assertEqual(still_there.state, 'posted')

    def test_mark_as_serviced_posts_chatter_message(self):
        self.vehicle.write({'last_service_odometer': 0, 'odometer': 15000})
        message_count_before = len(self.vehicle.message_ids)

        self.vehicle.action_mark_as_serviced()

        self.assertGreater(len(self.vehicle.message_ids), message_count_before)
