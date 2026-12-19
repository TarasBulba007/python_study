# This is a sample Python script.
from core.exceptions import AccountFrozenError
from core.status import Status
from core.currency import Currency
from accounts.bank_account import BankAccount


def main():
    active = BankAccount(None, "ivan-id", 1000, Status.ACTIVE, Currency.RUB)
    frozen = BankAccount(None, "mary-id", 500, Status.HOLD, Currency.USD)

    print(active)
    print(frozen)


    try :
        frozen.withdraw(100)
    except AccountFrozenError as e:
        print(e)

    try:
        frozen.deposit(100)
    except AccountFrozenError as e:
        print(e)

    active.deposit(250)
    active.withdraw(100)
    print(active.get_account_info())
    print(active)


if __name__ == "__main__":
    main()