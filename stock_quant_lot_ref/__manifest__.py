# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': "Stock quaint report lot reference",
    'description': """
        Add column for lot reference 
    """,
    'author': "Rosen Vladimirov",
    'website': "https://github.com/rosenvladimirov/stock-logistics-reporting",
    'category': 'Warehouse Management',
    'version': '11.0.0.1.0',
    'depends': [
        'stock'
    ],
    'data': [
        'views/stock_quant_lot_ref.xml',
    ],
    'demo': [
    ],
}