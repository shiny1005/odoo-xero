# -*- coding: utf-8 -*-
{
    'name': 'Q Finishes - Xero Integration',
    'version': '19.0.1.0.0',
    'category': 'Accounting',
    'summary': 'Xero two-way integration for contacts, invoices, and payments',
    'description': """
        Xero Integration for Q Finishes
        ===============================
        
        Features:
        * OAuth 2.0 authentication with Xero
        * Two-way contact sync (Odoo ↔ Xero)
        * Invoice sync (Odoo → Xero)
        * Payment sync (Odoo → Xero)
        * Scheduled automatic sync
        * Manual sync option
    """,
    'author': 'Q Finishes',
    'website': 'www.qfinishes.com.au',
    'depends': ['base', 'account', 'contacts'],
    'data': [
        'security/ir.model.access.csv',
        'data/ir_cron_data.xml',
        'views/xero_config_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
