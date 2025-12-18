from __future__ import annotations

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QLabel, QLineEdit, QPushButton, QListWidget, QListWidgetItem,
    QVBoxLayout, QHBoxLayout, QFormLayout, QDoubleSpinBox, QCheckBox, QGroupBox,
    QMessageBox, QStatusBar
)
class MainWindow(QMainWindow):
    create_requested = pyqtSignal(str, float, bool)   # name, starting_balance, is_savings
    deposit_requested = pyqtSignal(int, float)        # account_id, amount
    withdraw_requested = pyqtSignal(int, float)       # account_id, amount
    selection_changed = pyqtSignal(int)               # account_id

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Account Manager (MVC)")
        root = QWidget()
        self.setCentralWidget(root)

        self.account_list = QListWidget()
        self.account_list.currentItemChanged.connect(self._on_selection_changed)
        create_box = QGroupBox("Create Account")
        create_form = QFormLayout()
        self.name_input = QLineEdit()
        self.start_balance_input = QDoubleSpinBox()
        self.start_balance_input.setRange(0, 1_000_000_000)
        self.start_balance_input.setDecimals(2)
        self.start_balance_input.setValue(0.00)
        self.is_savings_check = QCheckBox("Savings account")
        self.btn_create = QPushButton("Create")
        self.btn_create.clicked.connect(self._emit_create)
        create_form.addRow("Name:", self.name_input)
        create_form.addRow("Starting balance:", self.start_balance_input)
        create_form.addRow("", self.is_savings_check)
        create_form.addRow("", self.btn_create)
        create_box.setLayout(create_form)
        actions_box = QGroupBox("Actions (Selected Account)")
        actions_layout = QVBoxLayout()
        amt_row = QHBoxLayout()
        self.amount_input = QDoubleSpinBox()
        self.amount_input.setRange(0, 1_000_000_000)
        self.amount_input.setDecimals(2)
        self.amount_input.setValue(10.00)
        amt_row.addWidget(QLabel("Amount:"))
        amt_row.addWidget(self.amount_input)
        btn_row = QHBoxLayout()
        self.btn_deposit = QPushButton("Deposit")
        self.btn_withdraw = QPushButton("Withdraw")
        self.btn_deposit.clicked.connect(self._emit_deposit)
        self.btn_withdraw.clicked.connect(self._emit_withdraw)
        btn_row.addWidget(self.btn_deposit)
        btn_row.addWidget(self.btn_withdraw)
        self.details_label = QLabel("Select an account to see details.")
        self.details_label.setWordWrap(True)
        self.total_label = QLabel("Total in bank: $0.00")
        actions_layout.addLayout(amt_row)
        actions_layout.addLayout(btn_row)
        actions_layout.addWidget(self.details_label)
        actions_layout.addWidget(self.total_label)
        actions_box.setLayout(actions_layout)
        left = QVBoxLayout()
        left.addWidget(QLabel("Accounts"))
        left.addWidget(self.account_list)
        right = QVBoxLayout()
        right.addWidget(create_box)
        right.addWidget(actions_box)
        right.addStretch()
        main = QHBoxLayout()
        main.addLayout(left, 2)
        main.addLayout(right, 3)
        root.setLayout(main)
        self.setStatusBar(QStatusBar())
    def _emit_create(self) -> None:
        self.create_requested.emit(
            self.name_input.text(),
            float(self.start_balance_input.value()),
            bool(self.is_savings_check.isChecked())
        )
    def _emit_deposit(self) -> None:
        account_id = self.get_selected_account_id()
        if account_id is None:
            self.show_error("Please select an account first.")
            return
        self.deposit_requested.emit(account_id, float(self.amount_input.value()))
    def _emit_withdraw(self) -> None:
        account_id = self.get_selected_account_id()
        if account_id is None:
            self.show_error("Please select an account first.")
            return
        self.withdraw_requested.emit(account_id, float(self.amount_input.value()))
    def _on_selection_changed(self, current: QListWidgetItem, previous: QListWidgetItem) -> None:
        account_id = self.get_selected_account_id()
        if account_id is not None:
            self.selection_changed.emit(account_id)
    def set_accounts(self, items: list[tuple[int, str]]) -> None:
        self.account_list.blockSignals(True)
        self.account_list.clear()
        for account_id, text in items:
            it = QListWidgetItem(text)
            it.setData(Qt.ItemDataRole.UserRole, account_id)
            self.account_list.addItem(it)
        self.account_list.blockSignals(False)
    def set_details(self, text: str) -> None:
        self.details_label.setText(text)
    def set_total(self, total: float) -> None:
        self.total_label.setText(f"Total in bank: ${total:,.2f}")
    def show_info(self, msg: str) -> None:
        self.statusBar().showMessage(msg, 5000)
    def show_error(self, msg: str) -> None:
        QMessageBox.critical(self, "Error", msg)
    def get_selected_account_id(self) -> int | None:
        it = self.account_list.currentItem()
        if not it:
            return None
        return int(it.data(Qt.ItemDataRole.UserRole))
