from __future__ import annotations
from dataclasses import dataclass
from typing import List, Optional
class AccountError(Exception):
@dataclass
class Account:
    name: str
    _balance: float
    MIN_BALANCE: float = 0.0  # class-level rule
    def __post_init__(self) -> None:
        self.name = self.name.strip()
        if not self.name:
            raise AccountError("Account name cannot be empty.")
        if self._balance < self.MIN_BALANCE:
            raise AccountError(f"Starting balance must be >= {self.MIN_BALANCE:.2f}.")
    @property
    def balance(self) -> float:
        return float(self._balance)
    @property
    def account_type(self) -> str:
        return "Account"
    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise AccountError("Deposit amount must be greater than 0.")
        self._balance += amount
    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise AccountError("Withdraw amount must be greater than 0.")
        if self._balance - amount < self.MIN_BALANCE:
            raise AccountError("Insufficient funds.")
        self._balance -= amount
class SavingsAccount(Account):
    INTEREST_RATE: float = 0.02          # 2% default
    DEPOSITS_BEFORE_INTEREST: int = 3    # apply after 3 deposits
    def __init__(self, name: str, starting_balance: float) -> None:
        super().__init__(name=name, _balance=starting_balance)
        self._deposit_count: int = 0
    @property
    def account_type(self) -> str:
        return "SavingsAccount"
    @property
    def deposit_count(self) -> int:
        return self._deposit_count
    def deposit(self, amount: float) -> Optional[float]:
        super().deposit(amount)
        self._deposit_count += 1
        if self._deposit_count >= self.DEPOSITS_BEFORE_INTEREST:
            interest = self._balance * self.INTEREST_RATE
            self._balance += interest
            self._deposit_count = 0
            return float(interest)
        return None
@dataclass
class AccountRecord:
    account_id: int
    account: Account
class Bank:
    def __init__(self) -> None:
        self._records: List[AccountRecord] = []
        self._next_id: int = 1
    def add_account(self, account: Account) -> int:
        account_id = self._next_id
        self._next_id += 1
        self._records.append(AccountRecord(account_id=account_id, account=account))
        return account_id
    def get_account(self, account_id: int) -> Account:
        for rec in self._records:
            if rec.account_id == account_id:
                return rec.account
        raise AccountError("Account not found.")
    def list_accounts(self) -> List[AccountRecord]:
        return list(self._records)
    def total_balance(self) -> float:
        return float(sum(rec.account.balance for rec in self._records))
