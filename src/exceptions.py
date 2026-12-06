
class AccountFrozenError(Exception):
    """Operation declined, this account is frozen"""


class AccountClosedError(Exception):
    """Operation declined, this account is closed"""


class InvalidOperationError(Exception):
    """Operation declined, this operation is invalid"""


class InsufficientFundsError(Exception):
    """Operation declined, this operation is insufficient funds"""