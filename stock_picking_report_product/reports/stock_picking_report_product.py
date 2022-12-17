# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import models, tools, fields, api, _

import logging

_logger = logging.getLogger(__name__)


class StockPickingReportVariantProduct(models.TransientModel):
    _name = 'stock.picking.report.variant.product'
    _description = 'Stock picking variant report abstract'

    origin_location_id = fields.Many2one(
        string='Origin Location',
        comodel_name='stock.location',
    )
    destination_location_id = fields.Many2one(
        string='Destination Location',
        comodel_name='stock.location',
    )
    partner_id = fields.Many2one(
        comodel_name='res.partner',
        string='Destination Address',
    )
    company_id = fields.Many2one(
        comodel_name='res.company',
        string='Company',
        default=lambda self: self.env['res.company']._company_default_get('stock.picking'),
    )
    name = fields.Char(
        string='Reference',
        default='/',
    )
    origin = fields.Char(
        string='Source Document',
    )
    date = fields.Date(
        string='Date',
        default=fields.Datetime.now,
    )
    stock_move_line_ids = fields.Many2many(
        comodel_name='stock.move.line',
        string='Stock move line',
    )

    @api.model
    def default_get(self, fields_list):
        res = super(StockPickingReportVariantProduct, self).default_get(fields_list)
        stock_move_line_ids = res.get('stock_move_line_ids', False) and res['stock_move_line_ids'][0][2]
        if not stock_move_line_ids:
            stock_move_line_ids = self._context.get('stock_move_line_ids')
        if not stock_move_line_ids and self._context.get('order_id') \
                and self._context.get('active_model') == 'stock.picking':
            picking_ids = self.env['stock.picking'].browse(self._context['order_id'])
            stock_move_line_ids = picking_ids.mapped('move_line_ids')
        else:
            stock_move_line_ids = self.env['stock.move.line'].browse(stock_move_line_ids)
        res['stock_move_line_ids'] = [(6, False, stock_move_line_ids.ids)]
        res['origin'] = '-'.join(set([x.picking_id.name for x in stock_move_line_ids]))
        return res

    def get_html(self, given_context=None):
        context = dict(self._context)
        _logger.info("CONTEXT get_html odoo:%s, given: %s" % (context, given_context))
        if given_context is None:
            given_context = context
        stock_move_line_ids = given_context.get('stock_move_line_ids')
        if not stock_move_line_ids:
            picking_ids = self.env['stock.picking'].browse(self._context['active_ids'])
            docs = picking_ids.mapped('move_line_ids')
        else:
            docs = self.env['stock.move.line'].browse(stock_move_line_ids)
        doc, headers, sub_headers, footer, pages = self.env['stock.picking.report.product'].get_cross_table(docs)
        rcontext = {
            'doc_ids': self.ids,
            'doc_model': 'stock.picking',
            'docs': self,
            'variants': doc,
            'headers': headers,
            'sub_headers': sub_headers,
            'count_sub_headers': len(sub_headers) + 1,
            'footers': footer,
            'pages': pages,
            'orders': docs,
            'env': self.env,
            'print_pdf': False,
            'context_timestamp': lambda t: fields.Datetime.context_timestamp(self.with_context(tz=self.env.user.tz), t),
        }
        result = {
            'html': self.env.ref('stock_picking_report_product.report_stock_picking_variant_base').with_context(context).render(rcontext)
        }
        # _logger.info("ORDER get_html %s\n:%s\n%s\n%s" % (order_id, self._context, rcontext, result))
        return result

    @api.multi
    def print_report(self, report_type='qweb-pdf', given_context=None):
        # self.ensure_one()
        context = dict(self.env.context)
        if given_context is None:
            given_context = context
        # picking_ids = self.env['stock.picking'].browse(context['active_ids'])
        # stock_move_line_ids = picking_ids.mapped('move_line_ids')

        _logger.info('PRINT REPORT %s:%s:%s' % (context, report_type, self))

        if report_type == 'xlsx':
            # order_id = self._context.get('order_id')
            # docs = self.env['sale.order'].browse(order_id)
            action = self.env.ref('stock_picking_report_product.action_mrp_order_planning_report_xlsx')
            return action.with_context(context).report_action(self, data={
                'order_id': context.get('active_ids'),
                # 'stock_move_line_ids': stock_move_line_ids,
            })
        else:
            action = self.env.ref('stock_picking_report_product.action_stock_picking_planning_qweb')
            return action.with_context(context).report_action(self, data={
                'print_pdf': True,
                'order_id': context.get('active_ids'),
                # 'stock_move_line_ids': stock_move_line_ids,
            })

    def get_buttons(self, given_context=None):
        retr = []
        retr.append({'name': _('Print'), 'action': 'print_report', 'data_id': False, 'ttype': 'qweb-pdf'})
        retr.append({'name': _('Export'), 'action': 'print_report', 'data_id': False, 'ttype': 'xlsx'})
        return retr


class StockPickingReportProductAbstract(models.AbstractModel):
    _name = 'report.stock_picking_report_product.stock_picking_variant'

    @api.model
    def get_report_values(self, docids, data=None):
        stock_move_line_ids = False
        if data:
            stock_move_line_ids = data.get('stock_move_line_ids')
        if not stock_move_line_ids:
            stock_move_line_ids = self._context.get('stock_move_line_ids')
        if not stock_move_line_ids and data.get('order_id'):
            picking_ids = self.env['stock.picking'].browse(data['order_id'])
            stock_move_line_ids = picking_ids.mapped('move_line_ids')
        if not stock_move_line_ids:
            stock_move_line_ids = docids
        _logger.info("ORDER get_report_values order_id=>%s\n:_context=>%s\n::data=>%s\n::docids=>%s" % (
            stock_move_line_ids, self._context, data, docids))

        if not stock_move_line_ids:
            return {
                'doc_ids': docids,
                'doc_model': 'stock.picking',
                'env': self.env,
                'context_timestamp': lambda t: fields.Datetime.
                context_timestamp(self.with_context(tz=self.env.user.tz), t),
            }

        report_id = self.env['stock.picking.report.variant.product'].\
            with_context(dict(self._context, active_model='stock.picking', order_id=docids)).create({})
        picking_id = report_id.stock_move_line_ids.mapped('picking_id')
        doc, headers, sub_headers, footer, pages = self.env['stock.picking.report.product'].\
            get_cross_table(report_id.stock_move_line_ids)
        # _logger.info("RESULT %s::%s" % (docids, data))
        return {
            'doc_ids': self._context.get('active_ids', False) or picking_id.ids,
            'doc_model': 'stock.picking',
            'docs': picking_id,
            'data': data,
            'variants': doc,
            'headers': headers,
            'sub_headers': sub_headers,
            'count_sub_headers': len(sub_headers) + 1,
            'footers': footer,
            'pages': pages,
            'orders': picking_id,
            'env': self.env,
            'print_pdf': True,
        }


class StockPickingReportProduct(models.AbstractModel):
    _name = 'stock.picking.report.product'
    _description = 'Stock Picking group by variants'
    _auto = False
    _rec_name = 'date'
    _order = 'date desc'

    picking_id = fields.Many2one('stock.picking', 'Stock Picking', readonly=True)
    company_id = fields.Many2one('res.company', 'Company', readonly=True)
    date = fields.Datetime('Order date', readonly=True)
    date_done = fields.Datetime('Order date', readonly=True)
    product_id = fields.Many2one('product.product', 'Product', readonly=True)
    product_tmpl_id = fields.Many2one('product.template', 'Product Template', readonly=True)
    name = fields.Char('Attribute Value', readonly=True)
    # key = fields.Char('Key')
    qty_done = fields.Float('Quantity', readonly=True)
    attribute_qty_done = fields.Float('Attribute Quantity', readonly=True)
    attribute_id = fields.Many2one('product.attribute', 'Attribute')
    attribute_value_id = fields.Many2one('product.attribute.value', 'Attribute value')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('waiting', 'Waiting Another Operation'),
        ('confirmed', 'Waiting'),
        ('assigned', 'Ready'),
        ('done', 'Done'),
        ('cancel', 'Cancelled'),
    ], string='Status', readonly=True)

    def get_report_header(self, order_id):
        values = self.env['product.attribute.value']
        products = order_id.mapped('product_id')
        for product in products:
            for line in product.attribute_value_ids:
                if product.product_tmpl_id.attribute_line_ids.filtered(lambda r:
                                                                       r.type_attribute == 'col'
                                                                       and r.attribute_id == line.attribute_id):
                    values |= line
        return sorted([x for x in values.with_context(lang=None).mapped('name')], key=lambda r: r)

    def _where_report(self):
        sql = ""
        return sql

    def get_cross_table(self, order_id):
        res = [{}]
        pages = [False]
        footer = {'Total': 0.0}
        values = self.env['product.attribute.value']
        rows = self.env['product.attribute.value']
        others = self.env['product.attribute.value']
        sequence_others = {}
        products = order_id.mapped('product_id')
        for product in products:
            sequence_others[product] = 0
            inx = 0
            for line in product.attribute_value_ids.sorted(lambda r: r.attribute_id.sequence):
                inx += 1
                if product.product_tmpl_id.attribute_line_ids.filtered(lambda r:
                                                                       r.type_attribute == 'col'
                                                                       and r.attribute_id == line.attribute_id):
                    values |= line
                if product.product_tmpl_id.attribute_line_ids.filtered(lambda r:
                                                                       r.type_attribute == 'row'
                                                                       and r.attribute_id == line.attribute_id):
                    rows |= line
                if product.product_tmpl_id.attribute_line_ids.filtered(lambda r:
                                                                       not r.type_attribute
                                                                       and r.attribute_id == line.attribute_id):
                    others |= line
                    if inx <= 2:
                        sequence_others[product] = inx
        # regexp_replace(name, '[^0-9\.]+', '', 'g')
        sql = """SELECT * FROM crosstab($$SELECT
dense_rank() OVER (ORDER BY sr.product_id)::int AS row_name,
sr.product_id,
string_agg(DISTINCT  vr.sequence::int || '+' || vr.name::varchar, ';') AS key,
sr.name,
sum(coalesce(qty_done, 0.0)) AS product_uom_qty
FROM stock_picking_report_product AS sr
LEFT JOIN sale_report_variant_product AS vr
    ON sr.product_id = vr.product_id WHERE id = ANY (%s) """ + self._where_report() + """GROUP BY sr.product_id, sr.name
ORDER BY 2,3$$, $$VALUES %s$$""" % ",".join(["('%s')" % x.name for x in values]) + \
              ") AS t (%s)" % 'row_no int,product_id int,key varchar,%s' % ",".join(
            ['"%s" float' % x.name for x in values])
        _logger.info("SQL %s" % sql)
        self.env.cr.execute(sql, (order_id.ids,))
        result = self.env.cr.dictfetchall()
        for line in result:
            line['product_id'] = self.env['product.product'].browse(line['product_id'])
        for line in sorted(result, key=lambda r: "%s-%s" % (r['product_id'].id, r['key'])):
            line_new = dict(line)
            line_new.pop('product_id')

            for row in rows:
                if set(line['product_id'].attribute_value_ids.ids) & set([row.id]):
                    if len(line['key'].split(';')) > 2:
                        other = line['key'].split(';')[-1]
                        other = other.split('+')[1]
                    else:
                        other = 'none'
                    # _logger.info("KEY: %s & %s = %s" % (line['product_id'].attribute_value_ids.ids, [row.id], line_new))
                    if not res[0].get(line['product_id'].product_tmpl_id):
                        res[0][line['product_id'].product_tmpl_id] = {}
                    if not res[0][line['product_id'].product_tmpl_id].get(other):
                        res[0][line['product_id'].product_tmpl_id][other] = {}

                    if not res[0][line['product_id'].product_tmpl_id][other].get(row):
                        res[0][line['product_id'].product_tmpl_id][other][row] = {}
                    if not res[0][line['product_id'].product_tmpl_id][other][row].get('Total'):
                        res[0][line['product_id'].product_tmpl_id][other][row]['Total'] = 0.0
                    for key, value in line_new.items():
                        if key in ['row_no', 'key']:
                            continue
                        # _logger.info("KEY %s=%s" % (key, value))
                        if not res[0][line['product_id'].product_tmpl_id][other][row].get(key):
                            res[0][line['product_id'].product_tmpl_id][other][row][key] = 0.0
                        if not value:
                            value = 0.0
                        # _logger.info("KEY %s::%s" % (res[0][line['product_id'].product_tmpl_id][row][key], value))
                        res[0][line['product_id'].product_tmpl_id][other][row][key] += value
                        if not footer.get(key):
                            footer[key] = 0.0
                        footer[key] += value
                        res[0][line['product_id'].product_tmpl_id][other][row]['Total'] += value
                        footer['Total'] += value
        # _logger.info("RES %s" % res)
        headers = [rows[0].attribute_id.name] + [values[0].attribute_id.name]
        sub_headers = self.get_report_header(order_id) + ['Total']
        # _logger.info("RESULT %s:::%s" % (result, headers))
        return [res], headers, sub_headers, footer, pages

    # pa.attribute_id,
    # pa_pp.product_attribute_value_id AS attribute_value_id

    def _select(self):
        sql = """SELECT sml.product_id as product_id,
    pa.name,
    CASE
        WHEN (SELECT COUNT(id) FROM product_attribute_line cpl WHERE cpl.product_tmpl_id = pp.product_tmpl_id) > 0 THEN
            sml.qty_done/(SELECT COUNT(id) FROM product_attribute_line cpl WHERE cpl.product_tmpl_id = pp.product_tmpl_id)
        ELSE
            sml.qty_done
    END  as qty_done,
    sml.qty_done as attribute_qty_done,
    sml.picking_id AS picking_id,
    sp.date AS date,
    sp.state,
    pp.product_tmpl_id AS product_tmpl_id,
    sp.company_id AS company_id,
    pa.attribute_id,
    pa_pp.product_attribute_value_id AS attribute_value_id,
    sml.id as id
"""
        return sql

    def _from(self):
        sql = """stock_move_line AS sml
LEFT JOIN stock_picking AS sp
    ON sml.picking_id = sp.id
LEFT JOIN product_product AS pp
    ON sml.product_id = pp.id
INNER JOIN product_attribute_value_product_product_rel AS pa_pp
    ON pa_pp.product_product_id = sml.product_id
INNER JOIN product_attribute_value AS pa
    ON pa_pp.product_attribute_value_id = pa.id
LEFT JOIN product_attribute_line AS pl
    ON pl.product_tmpl_id = pp.product_tmpl_id AND pl.attribute_id = pa.attribute_id
"""
        return sql

    def _group_by(self):
        sql = """sml.product_id, pa.name
        """
        return sql

    def _order_by(self):
        sql = """sml.product_id
        """
        return sql

    @api.model_cr
    def init(self):
        # self._table = sale_report_product
        tools.drop_view_if_exists(self.env.cr, self._table)
        self.env.cr.execute("""CREATE or REPLACE VIEW %s as (%s FROM %s)""" % (
            self._table, self._select(), self._from(),))
