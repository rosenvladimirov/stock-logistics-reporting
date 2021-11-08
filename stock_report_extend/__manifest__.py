# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    "name" : "Stock reports extended",
    "version" : "11.0.1.0",
    "author" : "dXFactory Ltd.",
    'category': 'Warehouse Management',
    "description": """
This fix and add same changes in base reports in stok managment application.
    """,
    'depends': [
        'stock',
        'report_theming',
    ],
    "demo" : [],
    "data" : [
              'data/report_paperformat.xml',
              'views/report_deliveryslip.xml',
              'views/report_stockpicking_operations.xml',
              'views/report_package_barcode.xml',
              'views/report_accepted_delivery.xml',
              'views/stock_report_views.xml',
              ],
    'license': 'Other proprietary',
    "installable": True,
}
