from __future__ import annotations
from PyQt6.QtCore import QObject
from model import Bank, Account, SavingsAccount, AccountError
from view import MainWindow
class AccountController(QObject):

nit__(self, bank: Bank, view: MainWindow) -> None:
        super().__init__()
        self.bank = bank
        self.view = view

        self.view.create_requested.connect(self.create_account)
        self.view.deposit_requested.connect(self.deposit)
        self.view.withdraw_requested.connect(self.withdraw)
        self.view.selection_changed.connect(self.refresh_details)

        self.refresh_all()

    def refresh_all(self) -> None:
        records = self.bank.list_accounts()
        items: list[tuple[int, str]] = []
        for rec in records:
            a = rec.account
            items.append((rec.account_id, f"#{rec.account_id} — {a.name} ({a.account_type})"))
        self.view.set_accounts(items)
        self.view.set_total(self.bank.total_balance())
        self.view.set_details("Select an account to see details.")

    def refresh_details(self, account_id: int) -> None:
        try:
            a = self.bank.get_account(account_id)
            details = [
                f"Account ID: {account_id}",
                f"Name: {a.name}",
                f"Type: {a.account_type}",
                f"Balance: ${a.balance:,.2f}",
            ]
            if isinstance(a, SavingsAccount):
                details.append(f"Deposits until interest: {a.DEPOSITS_BEFORE_INTEREST - a.deposit_count}")
                details.append(f"Interest rate: {a.INTEREST_RATE * 100:.2f}%")
            self.view.set_details("\n".join(details))
            self.view.set_total(self.bank.total_balance())
        except AccountError as e:
            self.view.show_error(str(e))
    def create_account(self, name: str, starting_balance: float, is_savings: bool) -> None:
        try:
            if is_savings:
                acct: Account = SavingsAccount(name, starting_balance)
            else:
                acct = Account(name=name, _balance=starting_balance)
            new_id = self.bank.add_account(acct)
            self.view.show_info(f"Created {acct.account_type} #{new_id}.")
            self.refresh_all()
        except AccountError as e:
            self.view.show_error(str(e))
    def deposit(self, account_id: int, amount: float) -> None:
        try:
            acct = self.bank.get_account(account_id)
            if isinstance(acct, SavingsAccount):
                interest = acct.deposit(amount)
                if interest is not None:
                    self.view.show_info(f"Deposit OK. Interest applied: ${interest:,.2f}")
                else:
                    self.view.show_info("Deposit OK.")
            else:
                acct.deposit(amount)
                self.view.show_info("Deposit OK.")
            self.refresh_details(account_id)
        except AccountError as e:
            self.view.show_error(str(e))
    def withdraw(self, account_id: int, amount: float) -> None:
        try:
            acct = self.bank.get_account(account_id)
            acct.withdraw(amount)
            self.view.show_info("Withdraw OK.")
            self.refresh_details(account_id)
        except AccountError as e:
            self.view.show_error(str(e))
