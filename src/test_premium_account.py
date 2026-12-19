import unittest

from currency import Currency
from exceptions import InsufficientFundsError, InvalidOperationError
from premium_account import PremiumAccount
from status import Status


class PremiumAccountTest(unittest.TestCase):

    def test_overdraft_keeps_limit(self):
        account = PremiumAccount(None, "ivan-id", 100, Status.ACTIVE,
                                 Currency.RUB, 5000, 50, 10)

        account.withdraw(120)
        info = account.get_account_info()
        self.assertEqual(info[1], -30)
        self.assertEqual(info[2], 50)

    def test_withdraw_above_increased_limit(self):
        account = PremiumAccount(None, "ivan-id", 1000, Status.ACTIVE,
                                 Currency.RUB, 500, 50, 10)
        with self.assertRaises(InvalidOperationError):
            account.withdraw(600)


if __name__ == "__main__":
    unittest.main()