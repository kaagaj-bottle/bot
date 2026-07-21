from PyQt6.QtCore import QObject, QThread, pyqtSignal

from rr import logger
from rr.events import pause, wait
from rr.exceptions import BotExit
from rr.utils.backoff import get_expo_backoff
from rr.utils.downloads import download_tesseract_lib


class WorkerSignals(QObject):
    complete = pyqtSignal()


class DependencyWorker(QThread):
    """
    This workers installs dependencies at the start and runs only once
    Note that dependecies are not python packages
    """

    def __init__(self):
        super().__init__()
        self.signals = WorkerSignals()

    def run(self):
        attempts = 0
        while True:
            try:
                pause()
                attempts += 1
                download_tesseract_lib()
                self.signals.complete.emit()
                break
            except BotExit:
                return
            except Exception:
                backoff = get_expo_backoff(10, attempts)
                logger.error("Failed to download/install dependencies.")
                logger.error(f"Retrying in {backoff}s...")
                wait(backoff)
