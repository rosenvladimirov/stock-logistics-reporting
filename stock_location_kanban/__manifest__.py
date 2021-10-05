# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': 'Add in location kanban views',
    'category': 'Warehouse Management',
    'license': 'AGPL-3',
    'author': 'Rosen Vladimirov, BioPrint Ltd., Odoo Community Association (OCA)',
    'version': '11.0.1.0.0',
    'website': 'https://github.com/rosenvladimirov/stock-logistics-reporting',
    'summary': "Added kanban views for locations",
    'depends': [
        'stock',
        'l10n_bg_extend_locations',
    ],
    'data': [
        'views/stock_location_views.xml',
    ],
    'demo': [
    ],
    'installable': True,
}
