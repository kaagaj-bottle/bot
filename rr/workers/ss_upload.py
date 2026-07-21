import time

from paramiko.ssh_exception import NoValidConnectionsError
from PyQt6.QtCore import QObject, QThread, pyqtSignal

from rr import logger
from rr.models import BotConfig, Session
from rr.utils.screenshot import screenshot_to_file
from rr.utils.ssh import upload_file_via_ssh


class WorkerSignals(QObject):
    exception = pyqtSignal(object)


class SSUploadWorker(QThread):
    # screenshot and upload
    def __init__(self, config: BotConfig, session: Session):
        super().__init__()
        self.signals = WorkerSignals()
        self.config = config
        self.session = session

    def run(self):
        try:
            if not self.session.screenshot_ssh_host:
                logger.error("Screenshot host is not configured.")
                return
            path = screenshot_to_file(self.config.title)
            upload_file_via_ssh(
                self.session.screenshot_ssh_host,
                self.session.screenshot_ssh_user,
                self.session.screenshot_ssh_pass,
                str(path),
                f"static/rush-royale/{time.time()}.png",
            )
        except NoValidConnectionsError:
            logger.error("Unable to connect to ssh server.")
            logger.error("Please make sure that ssh host is valid.")
        except Exception as e:
            self.signals.exception.emit(e)
