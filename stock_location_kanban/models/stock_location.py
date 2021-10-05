# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _

import logging
_logger = logging.getLogger(__name__)


class Location(models.Model):
    _inherit = "stock.location"

    color = fields.Integer('Color quantity', compute="_compute_has_quantity")
    # has_quantity = fields.Boolean('Has quantity', compute="_compute_has_quantity")

    @api.multi
    def _compute_has_quantity(self):
        for record in self:
            quantity = sum([x.quantity for x in self.env['stock.quant'].search([('location_id.usage', '=', 'internal'),
                                                                                ('location_id', 'child_of', [record.id])])])
            # _logger.info("QTY %s" % quantity)
            record.color = 1
            # record.has_quantity = False
            if quantity != 0:
                record.color = 4
                # record.has_quantity = True

    def get_location(self):
        action = self.env.ref('stock.action_location_form').read()[0]
        # action['res_id'] = self.id
        view_id = self.env.ref("stock.view_location_form")
        action['res_id'] = self.id
        action['view_type'] = 'form'
        action['view_mode'] = 'tree'
        action["views"] = [(view_id.id, "form")]
        action["view_id"] = view_id.id
        # _logger.info("ACTION %s" % action)
        return action
