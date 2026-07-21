import os
import shutil
from pathlib import Path
from tempfile import gettempdir

import httpx

from rr import logger
from rr.constants import TESSLIB_DIR

TESSLIB_URL = "https://tesseract-lib.sandbox.com.np/tesseract-lib.zip"


def download(url: str, extract_dir: str | Path | None = None):
    logger.info(f"Dowloading {url}...")
    temp_dir = Path(gettempdir())
    file = temp_dir / "temp.zip"
    with open(file, "wb") as fp:
        res = httpx.get(url)
        res.raise_for_status()
        fp.write(res.content)
    logger.info("Extracting...")
    shutil.unpack_archive(file, extract_dir)
    logger.info("Done.")


def download_tesseract_lib():
    if os.path.exists(TESSLIB_DIR):
        logger.info("tesseract-lib is already downloaded.")
        return
    download(TESSLIB_URL, TESSLIB_DIR)
