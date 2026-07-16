{
    'name': 'Fleet Service Billing Automation',
    'version': '19.0.1.0.0',
    'category': 'Human Resources/Fleet',
    'summary': 'Auto-generate draft vendor bills for vehicles due for service',
    'description': """
Fleet x Finance automation.

* Adds service_interval_km / estimated_service_cost / service_vendor_id to fleet.vehicle.
* Computes needs_service based on odometer distance since last service.
* Daily cron creates a draft vendor bill (account.move, in_invoice) per vehicle
  that needs service and doesn't already have one pending review.
* "Mark as Serviced" button resets the tracking baseline, logs to chatter,
  and removes any pending (draft) auto-generated bill for that vehicle.
""",
    'author': 'Suganya Loganathan',
    'license': 'LGPL-3',
    'depends': ['fleet', 'account'],
    'data': [
        'data/ir_cron.xml',
        'views/fleet_vehicle_views.xml',
        'views/account_move_views.xml',
    ],
    'installable': True,
    'application': False,
}
