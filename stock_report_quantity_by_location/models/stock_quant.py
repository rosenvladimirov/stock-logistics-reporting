# coding: utf-8
# Part of Odoo. See LICENSE file for full copyright and licensing details.

import re
from itertools import *
from operator import itemgetter
from odoo.osv import expression
from odoo.addons.stock.models.stock_quant import StockQuant as stockquant

from odoo import api, fields, models, tools, _

import logging
_logger = logging.getLogger(__name__)


class StockQuant(models.Model):
    _inherit = 'stock.quant'

    type = fields.Selection(related="product_id.type", string="Type")
