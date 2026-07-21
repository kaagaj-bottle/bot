import logging
import subprocess
import sys
import time
import traceback
from argparse import ArgumentParser, Namespace
from collections import deque
from logging import Formatter
from typing import Any, cast

import numpy as np
import pyqtgraph as pg  # type: ignore
import pywintypes
import sentry_sdk
from cv2.typing import MatLike
from httpx import HTTPStatusError
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QIcon, QImage, QPixmap
from PyQt6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QStatusBar,
    QWidget,
)
from sentry_sdk.integrations.logging import LoggingIntegration

from rr.constants import (
    ASSETS_DIR,
    OFFSET_RIGHT,
    OFFSET_TOP,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from rr.events import EXIT_EVENT, START_EVENT, WAKE_UP_CONDITION
from rr.exceptions import BotExit, ExistingProcessFound
from rr.gui.sidebar import Sidebar
from rr.logger import root as logger
from rr.models import BotConfig, LocalStorage, Session
from rr.utils.error_message import show_error_message
from rr.utils.handlers import PyQtHandler
from rr.utils.processes import check_existing_bot_processes
from rr.utils.screenshot import screenshot_to_file
from rr.utils.version import get_version
from rr.vision.exceptions import TemplateNotFound
from rr.workers.bot import BotWorker
from rr.workers.dependency import DependencyWorker
from rr.workers.ss_upload import SSUploadWorker


class MainWindow(QMainWindow):
    def __init__(self, args: Namespace, prod: bool = True):
        super().__init__()

        self.setWindowTitle(f"{args.worker} - Rush Royale Bot")
        self.setWindowIcon(QIcon(str(ASSETS_DIR / "favicon.ico")))
        primary_screen = QApplication.primaryScreen()
        if primary_screen is not None:
            screen_geom = primary_screen.availableGeometry()
            x = screen_geom.right() - WINDOW_WIDTH - OFFSET_TOP
            y = screen_geom.top() + OFFSET_RIGHT
            self.setGeometry(x, y, WINDOW_WIDTH, WINDOW_HEIGHT)

        # pyqtgraph configuration
        pg.setConfigOption("background", "w")
        pg.setConfigOption("antialias", True)

        # vairables
        self.vision_time = deque(maxlen=50)
        self.version = get_version()

        # intialize data types
        self.config = BotConfig.load(args.worker)
        self.storage = LocalStorage.load(args.worker)
        self.session = Session(
            prod=prod,
            server=args.server,
            worker=args.worker,
            arrange_window=not args.no_arrange_window,
        )
        if self.config.start:
            START_EVENT.set()
            with WAKE_UP_CONDITION:
                WAKE_UP_CONDITION.notify_all()

        # debug image widget
        self.debug_img = QLabel()
        default_img = np.ones((800, 480, 3), dtype=np.uint8) * 230
        self.on_display_img(default_img)

        # sidebar
        self.sidebar = Sidebar(self.config, self.session)

        # status
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage(f"Version: {self.version}")

        # set logger configuration
        formatter = Formatter("%(asctime)s %(message)s", "%H:%M:%S")
        handler = PyQtHandler()
        handler.setFormatter(formatter)
        handler.setLevel(logging.INFO)
        logger.addHandler(handler)  # rr logger

        # layout
        layout = QHBoxLayout()
        layout.addLayout(self.sidebar)
        layout.addWidget(self.debug_img)

        widget = QWidget()
        widget.setLayout(layout)
        self.setCentralWidget(widget)

        # set timer
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_account_timer)
        self.timer.start(1000)

        # version check timer (every 10 seconds)
        self.version_check_timer = QTimer(self)
        self.version_check_timer.timeout.connect(self.check_for_update)
        self.version_check_timer.start(10 * 1000)

        # workers
        self.bot_worker = BotWorker(self.config, self.storage, self.session)
        self.dependency_worker = DependencyWorker()
        self.screenshot_worker = SSUploadWorker(self.config, self.session)
        self.dependency_worker.start()

        # signals
        bot_signals = self.bot_worker.signals  # reduce line length
        bot_signals.display_img.connect(self.on_display_img)
        bot_signals.vision_time.connect(self.on_vision_time)
        bot_signals.stop.connect(self.sidebar.on_stop)
        bot_signals.exception.connect(self.on_exception)
        bot_signals.deck_changed.connect(self.sidebar.on_deck_change)
        bot_signals.game_mode_changed.connect(self.sidebar.on_game_mode_change)
        bot_signals.account_changed.connect(self.sidebar.on_account_change)
        bot_signals.account_changed.connect(self.update_window_title)
        bot_signals.sentry_dsn_changed.connect(self.on_sentry_dsn_change)
        self.dependency_worker.signals.complete.connect(self.on_deps_installed)
        self.sidebar.screenshot.connect(self.on_screenshot)
        self.sidebar.screenshot_upload.connect(self.on_screenshot_upload)
        self.sidebar.changed.connect(self.on_sidebar_change)
        self.sidebar.exception.connect(self.on_exception)
        self.screenshot_worker.signals.exception.connect(self.on_exception)
        handler.log.connect(self.sidebar.console.appendHtml)

    def on_exception(self, e: Exception):
        """
        This handler shows non technical error message to the users
        """
        if type(e) == BotExit:
            return
        logger.debug("".join(traceback.format_exception(e)))
        if type(e) == HTTPStatusError:
            text = e.response.text if e.response.status_code // 100 == 4 else "-"
            logger.error(
                "Bad Response\n"
                f"Status Code: {e.response.status_code}\n"
                f"URL: {e.response.url}\n"
                f"Text: {text}\n"
            )
        elif type(e) == TemplateNotFound:
            logger.error(f"Bot has missing assets: {e}")
        elif type(e) in (OSError, pywintypes.error):
            try:
                is_permission_error = (
                    e.args[2] == "Access is denied." or e.args[3] == 740
                )
            except IndexError:
                is_permission_error = False

            if is_permission_error:
                logger.error(
                    "Elevation required. "
                    "The action bot trying to perform requires elevation. "
                    "Please run the bot as admin.",
                )
            else:
                logger.error(
                    "Unhandled exception:<br/>%s",
                    "".join(traceback.format_exception(type(e), e, e.__traceback__))
                    .replace(" ", "&nbsp;")
                    .replace("\n", "<br/>"),
                )
        else:
            logger.error(
                "Unhandled exception:<br/>%s",
                "".join(traceback.format_exception(type(e), e, e.__traceback__))
                .replace(" ", "&nbsp;")
                .replace("\n", "<br/>"),
            )

    def on_deps_installed(self):
        self.bot_worker.start()

    def on_sentry_dsn_change(self, sentry_dsn: str):
        if self.session.prod:
            sentry_sdk.init(
                dsn=sentry_dsn,
                traces_sample_rate=1.0,
                release=f"rr-bot@{get_version()}",
                integrations=[LoggingIntegration(event_level=logging.FATAL)],
            )
            logger.info("Sentry initialized.")

    def on_sidebar_change(self, data: dict[str, Any]):
        self.config.__dict__.update(data)
        self.config.save()

    def on_screenshot(self):
        screenshot_to_file(self.bot_worker.config.title)

    def on_screenshot_upload(self):
        self.screenshot_worker.start()

    def on_display_img(self, img: MatLike):
        # takes the image from bot worker and render to pyqt widget
        # it takes 0.8ms to display, which is fine
        # cv2.imshow takes 0.15ms in comparision
        qimg = QImage(
            cast(bytes, img.data),
            img.shape[1],
            img.shape[0],
            img.strides[0],
            QImage.Format.Format_BGR888,
        )
        pix = QPixmap.fromImage(qimg)
        self.debug_img.setPixmap(pix)

    def on_vision_time(self, value: float):
        self.vision_time.append(value * 1000)  # to ms
        self.sidebar.vision_plot.setData(self.vision_time)

    def closeEvent(self, a0: Any):
        self.config.start = True
        self.config.save()
        logger.info("Gracefully shutting down threads...")
        EXIT_EVENT.set()
        with WAKE_UP_CONDITION:
            WAKE_UP_CONDITION.notify_all()
        self.screenshot_worker.wait()
        self.dependency_worker.wait()
        self.bot_worker.wait()
        logger.info("Done.")

    def update_account_timer(self):
        play_until = int(self.session.play_until - time.time())
        if play_until > 0:
            days, remainder = divmod(play_until, 86400)
            hours, remainder = divmod(remainder, 3600)
            minutes, seconds = divmod(remainder, 60)
            time_str = f"{days:02}:{hours:02}:{minutes:02}:{seconds:02}"

            self.sidebar.account_timer_label.setText(f" Time Left: {time_str}")
        else:
            self.sidebar.account_timer_label.setText(" Time Left: --:--:--:--")

    def update_window_title(
        self,
        id: int,
        email: str,
        instance: str,
        new_acc: bool,
        worker: str,
        clan: str,
    ):
        self.setWindowTitle(f"{worker} - {email}")
        self.showMinimized()

    def restart_after_exit(self):
        subprocess.Popen(self.restart_cmd)

    def check_for_update(self):
        try:
            latest = get_version()
            if latest != self.version:
                logger.info(
                    f"New version detected ({latest}), restarting bot to update from {self.version}."
                )
                # relaunch with same server and worker
                server = self.session.server
                worker = self.session.worker
                if not server or not worker:
                    logger.error("Cannot determine server or worker for restart.")
                    return
                python_exe = sys.executable

                # Verify the new package can be imported before restarting
                # Retry up to 5 times with 2 second intervals in case
                # the package is still being installed
                max_retries = 5
                retry_delay = 2
                last_error = ""
                for attempt in range(1, max_retries + 1):
                    verify_result = subprocess.run(
                        [python_exe, "-c", "from rr.gui.app import main"],
                        capture_output=True,
                        timeout=30,
                    )
                    if verify_result.returncode == 0:
                        break
                    last_error = verify_result.stderr.decode(errors="replace")
                    if attempt < max_retries:
                        logger.warning(
                            f"Import verification failed (attempt {attempt}/{max_retries}), "
                            f"retrying in {retry_delay}s..."
                        )
                        time.sleep(retry_delay)
                else:
                    # All retries failed
                    logger.error(
                        f"Cannot auto-restart: new version has import errors after "
                        f"{max_retries} attempts. Please restart manually. Error: {last_error}"
                    )
                    return

                self.restart_cmd = [python_exe, "-m", "rr", str(server), str(worker)]
                app = QApplication.instance()
                if app is None:
                    logger.error("QApplication instance not running.")
                    return
                # Connect restart AFTER full quit
                app.aboutToQuit.connect(self.restart_after_exit)
                app.quit()
        except Exception as e:
            logger.exception(f"Version check failed: {e}")


def main(prod: bool = True):
    try:
        parser = ArgumentParser()
        parser.add_argument("server")
        parser.add_argument("worker")
        parser.add_argument("--no-minimized", action="store_true")
        parser.add_argument("--no-arrange-window", action="store_true")
        parser.add_argument("--version", action="version", version=get_version())
        # using parse_known_args helps with unsupported args
        # useful when deprecating arguments
        args, _ = parser.parse_known_args()
        app = QApplication([])
        check_existing_bot_processes(args.server, args.worker)
        window = MainWindow(args, prod=prod)
        if args.no_minimized:
            window.setWindowState(Qt.WindowState.WindowMinimized)
        window.show()
        app.exec()
    except ExistingProcessFound as e:
        show_error_message("Error initializing the bot", str(e))
