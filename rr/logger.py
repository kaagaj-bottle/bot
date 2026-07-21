import logging
import os
import sys
from logging import Formatter, LogRecord, StreamHandler
from logging.handlers import RotatingFileHandler

from rr.constants import LOGS_DIR

NEGATIVE = 25

logging.addLevelName(NEGATIVE, "INFO")


class ColorFormatter(logging.Formatter):
    grey = "\x1b[38;20m"
    blue = "\x1b[38;5;39m"
    yellow = "\x1b[33;20m"
    red = "\x1b[31;20m"
    bold_red = "\x1b[31;1m"
    reset = "\x1b[0m"

    colors = {
        NEGATIVE: red,
        logging.DEBUG: grey,
        logging.INFO: blue,
        logging.WARNING: yellow,
        logging.ERROR: red,
        logging.CRITICAL: bold_red,
    }

    def format(self, record: LogRecord):
        color = self.colors.get(record.levelno, self.grey)
        message = super().format(record)
        return color + message + self.reset


def create_file_handler(worker_id: str):
    os.makedirs(LOGS_DIR, exist_ok=True)
    log_path = LOGS_DIR / f"rr-{worker_id}.txt"
    file_handler = RotatingFileHandler(log_path, maxBytes=1_048_576, backupCount=100)
    file_handler.setFormatter(formatter)
    file_handler.setLevel(logging.DEBUG)
    return file_handler


# intialize logger
root = logging.getLogger("rr-bot")
root.setLevel(logging.DEBUG)


# formatter
fmt = "%(asctime)s - %(levelname)s - %(message)s"
datefmt = "%m/%d/%Y %I:%M:%S %p"
formatter = Formatter(fmt, datefmt)
color_formatter = ColorFormatter(fmt, datefmt)

# stream handler
stream_handler = StreamHandler(sys.stdout)
stream_handler.setFormatter(color_formatter)
stream_handler.setLevel(logging.INFO)
root.addHandler(stream_handler)


# ---------------------------------------------------------------------------
# Utility functions at module level.
# Basically delegate everything to the root logger.
# # ---------------------------------------------------------------------------
def critical(msg: str):
    root.critical(msg)


def error(msg: str):
    root.error(msg)


def exception(msg: str):
    root.exception(msg)


def warning(msg: str):
    root.warning(msg)


def info(msg: str):
    root.info(msg)


def debug(msg: str):
    root.debug(msg)


def negative(msg: str):
    if root.isEnabledFor(NEGATIVE):
        root.log(NEGATIVE, msg)
