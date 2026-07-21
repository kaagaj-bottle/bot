import os
import time

import cv2

from rr import logger
from rr.constants import SCREENSHOT_DIR
from rr.screen import get_web_img


def screenshot_to_file(title: str, label: str = ""):
    img = get_web_img(f"{title} - Brave")
    suffix = f"_{label}" if label else ""
    file_path = SCREENSHOT_DIR / f"{time.time()}{suffix}.png"
    logger.info(f"Saving screenshot to {file_path}...")
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    cv2.imwrite(str(file_path), img)
    return file_path
