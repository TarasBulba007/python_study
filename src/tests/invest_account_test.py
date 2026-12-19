import unittest

from core.currency import Currency
from core.exceptions import InvalidOperationError, InsufficientFundsError
from accounts.investment_account import InvestmentAccount
from core.status import Status


class InvestAccountTest(unittest.TestCase):

    def test_invest_moves_money_to_portfolio(self):
        account = InvestmentAccount(None, "ann-id", 1000, Status.ACTIVE, Currency.RUB)
        account.invest("stocks", 300)
        info = account.get_account_info()
        self.assertEqual(info[1], 700)
        self.assertEqual(info[2]["stocks"], 300)


    def test_yearly_growrh(self):
        account = InvestmentAccount(None, "ann-id", 2000, Status.ACTIVE, Currency.RUB)
        account.invest("stocks", 1000)
        account.invest("bonds", 500)
        account.invest("etf", 500)
        growth = account.project_yearly_growth({"stocks": 10, "bonds": 4, "etf": 7})
        self.assertEqual(growth, 155)

    def test_unknown_asset_rejected(self):
        account = InvestmentAccount(None, "ann-id", 2000, Status.ACTIVE, Currency.RUB)
        with self.assertRaises(InvalidOperationError):
            account.invest("gold", 1000)

    def test_invest_rejects_when_not_enough_money(self):
        account = InvestmentAccount(None, "ann-id", 1000, Status.ACTIVE, Currency.RUB)
        with self.assertRaises(InsufficientFundsError):
            account.invest("stocks", 1001)

if __name__ == "__main__":
    unittest.main()