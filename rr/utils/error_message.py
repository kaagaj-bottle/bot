from PyQt6.QtGui import QIcon
from PyQt6.QtWidgets import QMessageBox

from rr.constants import ASSETS_DIR


def show_error_message(title: str, message: str):
    msg = QMessageBox()
    msg.setIcon(QMessageBox.Icon.Critical)
    msg.setWindowIcon(QIcon(str(ASSETS_DIR / "favicon.ico")))
    msg.setText(title)
    msg.setInformativeText(message)
    msg.setWindowTitle("Error")
    msg.exec()
