# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _


class StockMoveLine(models.Model):
    _inherit = "stock.move.line"

    company_id = fields.Many2one('res.company', 'Company', related="move_id.company_id", index=True, store=True)
