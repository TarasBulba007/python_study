import uuid

from core.exceptions import InvalidOperationError


def check_age(age):
    if age < 18:
        raise InvalidOperationError("age of client should be greater than or equal to 18")


class Client:

    def __init__(self, id, name, last_name, status, accounts, contacts, age, password):
        check_age(age)
        if id is None or str(id).strip() == "" or not isinstance(id, uuid.UUID):
            self.id = uuid.uuid4().hex[:8]
        else:
            self.id = str(id).strip()
        self.name = name
        self.last_name = last_name
        self.status = status
        self.accounts = accounts
        self.contacts = contacts
        self.password = password
        self.failed_attempts = 0
        self.suspicious = False