
# This file is part of Tryton.  The COPYRIGHT file at the top level of
# this repository contains the full copyright notices and license terms.

from unittest.mock import patch

from trytond.pool import Pool
from trytond.tests.test_tryton import (
    DB_NAME, USER, ModuleTestCase, activate_module)
from trytond.transaction import Transaction
from trytond.modules.aeat_sii.tools import unaccent
from trytond.modules.company.tests import CompanyTestMixin


class AeatSiiTestCase(CompanyTestMixin, ModuleTestCase):
    'Test AeatSii module'
    module = 'aeat_sii'
    extras = ['account_invoice_intercompany', 'party_identifier', 'sale',
        'purchase', 'aeat_303']

    @classmethod
    def setUpClass(cls):
        # account_es looks up Spain and its subdivisions during activation.
        with patch.multiple(cls, module='country', extras=None):
            super().setUpClass()
        with Transaction().start(DB_NAME, USER):
            pool = Pool()
            Country = pool.get('country.country')
            Subdivision = pool.get('country.subdivision')
            spain = Country(name='Spain', code='ES', code3='ESP')
            spain.subdivisions = [
                Subdivision(name='Ceuta', code='ES-CE'),
                Subdivision(name='Melilla', code='ES-ML'),
                Subdivision(name='Canarias', code='ES-CN'),
                ]
            spain.save()
        activate_module([cls.module, *cls.extras], lang=cls.language)

    def test_unaccent(self):
        for value, result in [
                ('aeiou', b'aeiou'),
                ('áéíóú', b'aeiou'),
                ('__aéiou__', b'aeiou'),
                ('__aé@ou__', b'aeou'),
                ]:
            self.assertEqual(unaccent(value), result)


del ModuleTestCase
