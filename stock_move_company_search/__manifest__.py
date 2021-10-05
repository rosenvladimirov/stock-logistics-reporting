# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': 'Stock Move Line Search views by company',
    'summary': "Extend Stock Move Line for company linked views",
    'version': '11.0.1.0.0',
    'license': 'AGPL-3',
    'author': 'Rosen Vladimirov,'
              'BioPrint Ltd.',
    'website': 'https://github.com/rosenvladimirov/stock-logistics-reporting',
    'depends': [
        'stock',
    ],
    'data': [
        'views/stock_move_line_views.xml',
        'views/stock_production_lot_views.xml',
    ],

}
