import os

import cv2

from rr.constants import ASSETS_DIR
from rr.vision.exceptions import TemplateNotFound


def get_template(name: str, flags: int = cv2.IMREAD_UNCHANGED):
    file_path = str(ASSETS_DIR / "templates" / f"{name}.png")
    if not os.path.isfile(file_path):
        raise TemplateNotFound(f'Tempalte "{name}" not found.')
    tmpl = cv2.imread(file_path, flags)
    return tmpl
