{
    'name': 'Update Income Account on Invoice Lines',
    'version': '19.0.1.0.0',
    'category': 'Accounting',
    'summary': 'Bulk-update the income account on all lines of a draft invoice via a wizard',
    'description': """
Adds an "Update Income Account" button to the Customer/Vendor Invoice form.

* Visible only while the invoice is in Draft status.
* Opens a popup where the user picks a new income account.
* On confirm, applies that account to every product line on the invoice.
""",
    'author': 'Suganya Loganathan',
    'license': 'LGPL-3',
    'depends': ['account'],
    'data': [
        'security/ir.model.access.csv',
        'wizard/update_income_account_wizard_view.xml',
        'views/account_move_view.xml',
    ],
    'installable': True,
    'application': False,
}
