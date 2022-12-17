# Copyright 2022 Rosen Vladimirv, BioPrint Ltd.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

{
    'name': 'Stock Picking Report Product',
    'summary': """
        Report by variants""",
    'version': '11.0.1.0.0',
    'license': 'AGPL-3',
    'author': 'Rosen Vladimirv, BioPrint Ltd.,Odoo Community Association (OCA)',
    'website': 'https://github.com/rosenvladimirov/stock-logistics-workflow',
    'depends': [
        'stock',
        'report_xlsx',
        'l10n_bg_extend',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/report_template.xml',
        'reports/stock_picking_report_product.xml',
        'views/stock_picking_views.xml',
    ],
    'qweb': [
        'static/src/xml/stock_picking_variant_mgmt_template.xml',
    ],
    'demo': [
    ],
}
