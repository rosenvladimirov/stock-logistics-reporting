# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': 'Stock picking quantity total',
    'category': 'Warehouse Management',
    'license': 'AGPL-3',
    'author': 'Rosen Vladimirov, BioPrint Ltd., Odoo Community Association (OCA)',
    'version': '11.0.1.0.0',
    'website': 'https://github.com/rosenvladimirov/stock-logistics-reporting',
    'summary': "Added sum for quantity total",
    'depends': [
        'stock',
    ],
    'data': [
        'views/stock_picking_view.xml',
    ],
    'demo': [
    ],
    'installable': True,
}
