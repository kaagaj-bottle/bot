import logging
from logging import Handler, LogRecord

from PyQt6.QtCore import QObject, pyqtSignal

from rr import logger

COLORS = {
    # colors from https://www.radix-ui.com/colors
    logging.DEBUG: "#202020",
    logging.INFO: "#107d98",
    logger.NEGATIVE: "#d13415",
    logging.WARNING: "#cc4e00",
    logging.ERROR: "#d13415",
    logging.CRITICAL: "#d13415",
}


class PyQtHandler(Handler, QObject):
    log = pyqtSignal(str)
    disabled = False

    def __init__(self):
        Handler.__init__(self)
        QObject.__init__(self)
        # disable logging when window is closed to prevent RuntimeError
        self.destroyed.connect(self.disable)

    @staticmethod
    def disable():
        PyQtHandler.disabled = True

    def emit(self, record: LogRecord):
        if PyQtHandler.disabled:
            return
        msg = self.format(record)
        color = COLORS[record.levelno]
        self.log.emit(f"<span style='color: {color};'>{msg}</span>")
