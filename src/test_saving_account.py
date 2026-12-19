import unittest

from saving_account import SavingsAccount
from currency import Currency
from exceptions import InsufficientFundsError
from status import Status


class SavingAccountTest(unittest.TestCase):

    def test_monthly_interest(self):
        account = SavingsAccount(None, "helga-id", 1000, Status.ACTIVE,
                                 Currency.RUB, 200, 10)

        account.apply_monthly_interest()
        self.assertEqual(account.get_account_info()[1], 1100)

    def test_withdraw(self):
        account = SavingsAccount(None, "helga-id", 1000, Status.ACTIVE,
                                 Currency.RUB, 200, 10)
        with self.assertRaises(InsufficientFundsError):
            account.withdraw(900)



if __name__ == '__main__':
    unittest.main()