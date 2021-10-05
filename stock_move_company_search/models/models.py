# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import SUPERUSER_ID
from odoo import _, api, models
from odoo.osv.query import Query

import logging

_logger = logging.getLogger(__name__)

_where_calc_orig = models.BaseModel._where_calc


# TODO: ameliorer avec NULL
@api.model
def _where_calc(self, domain, active_test=True):
    """Computes the WHERE clause needed to implement an OpenERP domain.
    :param domain: the domain to compute
    :type domain: list
    :param active_test: whether the default filtering of records with ``active``
                        field set to ``False`` should be applied.
    :return: the query expressing the given domain as provided in domain
    :rtype: osv.query.Query
    """
    # if the object has a field named 'active', filter out all inactive
    # records unless they were explicitely asked for
    if self._uid == SUPERUSER_ID:
        return _where_calc_orig(self, domain, active_test=active_test)

    if 'company_id' in self._fields and not self._context.get('company_test', False):
        if not any(item[0].find('company_id') > 0 for item in domain if isinstance(item[0], str)):
            domain = ["|", ('company_id', '=', False), ('company_id', '=', self.env.user.company_id.id)] + domain

    if 'active' in self._fields and active_test and self._context.get('active_test', True):
        # the item[0] trick below works for domain items and '&'/'|'/'!'
        # operators too
        if not any(item[0] == 'active' for item in domain):
            domain = [('active', '=', 1)] + domain

    if domain:
        #_logger.info("DOMAIN MODELS %s=>%s" % (self._name, domain))
        e = expression.expression(domain, self)
        tables = e.get_tables()
        where_clause, where_params = e.to_sql()
        where_clause = [where_clause] if where_clause else []
    else:
        where_clause, where_params, tables = [], [], ['"%s"' % self._table]

    return Query(tables, where_clause, where_params)


models.BaseModel._where_calc = _where_calc

from odoo.osv import expression
