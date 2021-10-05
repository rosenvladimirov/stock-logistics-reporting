# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    "name": "Inventory Comments",
    "summary": "Comments texts templates on Inventory list documents",
    "version": "11.0.1.0.0",
    "category": "Warehouse Management",
    "website": "https://github.com/rosenvladimirov/stock-logistics-reporting",
    "author": "Rosen Vladimirov,"
              "BioPrint Ltd.",
    "license": "AGPL-3",
    "depends": [
        "stock",
        "base_comment_template",
    ],
    "data": [
        "views/stock_inventory_views.xml",
    ],
    'installable': True,
}
