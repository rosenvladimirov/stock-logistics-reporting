# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _


class Product(models.Model):
    _inherit = "product.template"

    def action_view_stock_move(self):
        self.ensure_one()
        # if self.product_variant_count == 1:
        #     product_ids = [self.product_variant_id.id]
        # else:
        #     product_ids = self.mapped('product_variant_ids').ids
        action = self.env.ref('stock.stock_move_action').read()[0]
        action['domain'] = [('product_id', 'in', self.mapped('product_variant_ids').ids)]
        return action
