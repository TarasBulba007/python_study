from core.exceptions import InvalidOperationError
from core.status import Status
from datetime import datetime


class Bank:
    def __init__(self, clients):
        self.clients = {}
        for client in clients:
            self.add_client(client)

    def _find_client(self, client_id):
        client = self.clients.get(client_id)
        if client is None:
            raise InvalidOperationError("Client not found")
        return client

    def _find_account(self, client, account_id):
        for account in client.accounts:
            if account.account_id == account_id:
                return account
        raise InvalidOperationError("Account not found")


    def add_client(self, client):
        self.clients[client.id] = client


    def open_account(self, client_id, account):
        self._ensure_operations_allowed()
        client = self._find_client(client_id)
        if account.client_id != client.id:
            raise InvalidOperationError("account belongs to another client")
        client.accounts.append(account)


    def close_account(self, client_id, account):
        self._ensure_operations_allowed()
        client = self._find_client(client_id)
        client.accounts.remove(account)


    def freeze_account(self, client_id, account_id):
        self._ensure_operations_allowed()
        client = self._find_client(client_id)
        account = self._find_account(client, account_id)
        account.status = Status.HOLD

    def unfreeze_account(self, client_id, account_id):
        self._ensure_operations_allowed()
        client = self._find_client(client_id)
        account = self._find_account(client, account_id)
        account.status = Status.ACTIVE

    def authenticate_client(self, client_id, password):
        client = self._find_client(client_id)
        if client.status == Status.HOLD:
            raise InvalidOperationError("Client is blocked")
        if client.password != password:
            client.suspicious = True
            client.failed_attempts += 1
            if client.failed_attempts >= 3:
                client.status = Status.HOLD
                raise InvalidOperationError("Client is blocked")
            raise InvalidOperationError("Invalid password")
        client.suspicious = False
        client.failed_attempts = 0

    def search_accounts(self, client_id):
        client = self._find_client(client_id)
        return client.accounts

    def _ensure_operations_allowed(self):
        hour = datetime.now().hour
        if 0 <= hour < 5:
            raise InvalidOperationError("operations are forbidden at night")

    def get_total_balance(self):
        total = 0
        for client in self.clients.values():
            for account in client.accounts:
                total += account.get_balance()
        return total

    def get_clients_ranking(self):
        ranking = []
        for client in self.clients.values():
            total = 0
            for account in client.accounts:
                total += account.get_balance()
            ranking.append((client, total))
        ranking.sort(key=lambda item: item[1], reverse=True)
        return ranking