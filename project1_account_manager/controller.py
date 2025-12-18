import sys
from PyQt6.QtWidgets import QApplication
from model import Bank
from view import MainWindow
from controller import AccountController
def main() -> None:
    app = QApplication(sys.argv)
    bank = Bank()
    window = MainWindow()
    AccountController(bank, window)
    window.resize(900, 500)
    window.show()
    sys.exit(app.exec())
if __name__ == "__main__":
    main()
