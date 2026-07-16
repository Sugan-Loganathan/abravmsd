{
    'name': 'JEA Custom Invoice Layout',
    'version': '19.0.1.0.0',
    'summary': 'Custom invoice fields and PDF layout matching JEA Design Services template',
    'description': """
        Adds Job #, TRN, Order Ref, Payment Schedule, Project and per-line
        Claim % fields to customer invoices, plus a redesigned PDF report
        that reproduces the JEA Design Services invoice layout (header
        blocks, order-ref/payment/project table, SI#/CLAIM columns, VAT
        rate+amount columns, amount in words, stamp image and bank
        payment-information footer).
    """,
    'category': 'Accounting/Accounting',
    'author': 'Suganya Loganathan',
    'license': 'LGPL-3',
    'depends': ['account'],
    'data': [
        'views/account_move_views.xml',
        'views/res_company_views.xml',
        'report/invoice_report.xml',
    ],
    'installable': True,
    'application': False,
}
