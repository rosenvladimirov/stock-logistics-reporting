# Copyright 2019 Ecosoft Co., Ltd. (http://ecosoft.co.th)
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models

import logging

_logger = logging.getLogger(__name__)


class StockInventoryValuationView(models.TransientModel):
    _name = 'stock.inventory.valuation.view'
    _description = 'Stock Inventory Valuation View'

    display_name = fields.Char()
    qty_at_date = fields.Float()
    uom_id = fields.Many2one(
        comodel_name='product.uom',
    )
    currency_id = fields.Many2one(
        comodel_name='res.currency',
    )
    cost_currency_id = fields.Many2one(
        comodel_name='res.currency',
    )
    categ_id = fields.Many2one(
        comodel_name='product.category',
    )
    standard_price = fields.Float()
    stock_value = fields.Float()
    account_value = fields.Float()
    cost_method = fields.Char()


class StockInventoryCategValuationView(models.TransientModel):
    _name = 'stock.inventory.categ.valuation.view'
    _description = 'Stock Inventory Category valuation View'

    display_name = fields.Char()
    stock_value = fields.Float()
    account_value = fields.Float()
    categ_id = fields.Many2one('product.category', 'Product category')
    account_id = fields.Many2one('account.account', 'Account name')
    account_display_name = fields.Char()
    # results = fields.Many2many(comodel_name='stock.inventory.valuation.view',
    #                            relation='stock_inventory_rel',
    #                            column1='categ_report_id',
    #                            column2='report_id',
    #                            string='Result data')


class StockInventoryValuationReport(models.TransientModel):
    _name = 'report.stock.inventory.valuation.report'
    _description = 'Stock Inventory Valuation Report'

    # Filters fields, used for data computation
    company_id = fields.Many2one(
        comodel_name='res.company',
    )
    compute_at_date = fields.Integer()
    date = fields.Datetime()

    # Data fields, used to browse report data
    results = fields.Many2many(
        comodel_name='stock.inventory.valuation.view',
        compute='_compute_results',
        help='Use compute fields, so there is nothing store in database',
    )
    category_result = fields.Many2many(
        comodel_name='stock.inventory.categ.valuation.view',
        compute='_compute_category_results',
        help='Use compute fields by Category, so there is nothing store in database',
    )
    categ_ids = fields.Many2many('product.category', string='Category')
    use_category = fields.Boolean()
    show_account = fields.Boolean()

    @api.model
    def get_results(self, category):
        def compare_category(categ, categ_id):
            if categ_id == categ \
                    or (categ_id.parent_left > categ.parent_left
                        and categ_id.parent_right < categ.parent_right):
                # _logger.info("CATEGORY %s == %s: %s > %s and %s < %s" % (categ_id, categ, categ_id.parent_left,
                #                                                          categ.parent_left, categ_id.parent_right,
                #                                                          categ.parent_right))
                return True
            return False

        return self.results.filtered(lambda r: compare_category(category, r.categ_id))

    @api.multi
    def _compute_results(self):
        self.ensure_one()
        if not self.compute_at_date:
            self.date = fields.Datetime.now()

        products = self.env['product.product']. \
            search([('type', '=', 'product'), ('qty_available', '!=', 0)]). \
            with_context(dict(to_date=self.date, company_owned=True,
                              create=False, edit=False))
        ReportLine = self.env['stock.inventory.valuation.view']
        for product in products:
            categ_id = product.categ_id
            property_stock_valuation_account_id = product.product_tmpl_id._get_product_accounts()['stock_valuation']
            line = {
                'display_name': product.with_context(lang=self.env.user.lang).display_name,
                'qty_at_date': product.qty_available,
                'uom_id': product.uom_id,
                'currency_id': product.currency_id,
                'cost_currency_id': product.currency_id,
                'standard_price': product.account_standard_price,
                'stock_value': product.stock_value,
                'account_value': product.account_value,
                'cost_method': product.cost_method,
                'categ_id': categ_id,
                'account_id': property_stock_valuation_account_id,
                'account_display_name': property_stock_valuation_account_id.with_context(
                    lang=self.env.user.lang).display_name,
            }
            if product.qty_available != 0:
                self.results += ReportLine.new(line)

    @api.multi
    def _compute_category_results(self):
        self.ensure_one()

        def compare_category(categ, categ_id):
            if categ_id == categ \
                    or (categ_id.parent_left > categ.parent_left
                        and categ_id.parent_right < categ.parent_right):
                # _logger.info("CATEGORY SUM %s == %s: %s > %s and %s < %s" % (categ_id, categ, categ_id.parent_left,
                #                                                          categ.parent_left, categ_id.parent_right,
                #                                                          categ.parent_right))
                return True
            return False

        CategoryLine = self.env['stock.inventory.categ.valuation.view']
        if self.show_account:
            categories = self.categ_ids.sorted(lambda r: r.property_stock_valuation_account_id
                                                         and r.property_stock_valuation_account_id.code or '')
        else:
            categories = self.categ_ids.sorted(lambda r: r.display_name)
        for category in categories:
            products = self.results.filtered(lambda r: compare_category(category, r.categ_id))
            # _logger.info("PRODUCTS %s" % products)
            if products:
                line = {
                    'display_name': category.with_context(lang=self.env.user.lang).display_name,
                    'stock_value': sum([x.stock_value for x in products]),
                    'account_value': sum([x.account_value for x in products]),
                    'categ_id': category,
                    'account_id': category.property_stock_valuation_account_id,
                    'account_display_name': category.property_stock_valuation_account_id.with_context(
                        lang=self.env.user.lang).display_name,
                    # 'results': [(6, False, products.ids)],
                }
                # _logger.info("PRODUCT LINE %s" % line)
                self.category_result += CategoryLine.new(line)

    @api.multi
    def print_report(self, report_type='qweb'):
        self.ensure_one()
        action = report_type == 'xlsx' and self.env.ref(
            'stock_inventory_valuation_report.action_stock_inventory_valuation_report_xlsx') or \
                 self.env.ref('stock_inventory_valuation_report.action_stock_inventory_valuation_report_pdf')
        return action.report_action(self, config=False)

    def _get_html(self):
        result = {}
        rcontext = {}
        report = self.browse(self._context.get('active_id'))
        if report:
            rcontext['o'] = report
            result['html'] = self.env.ref(
                'stock_inventory_valuation_report.report_stock_inventory_valuation_report_html').render(rcontext)
        return result

    @api.model
    def get_html(self, given_context=None):
        return self.with_context(given_context)._get_html()
