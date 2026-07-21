import cv2
from cv2.typing import MatLike
from diff_ocr.exceptions import DiffOCRError

from rr.constants import WHITE
from rr.labels import RECTANGLES
from rr.vision.ocr import OCR
from rr.vision.utils import crop


def get_eog_trophy(img: MatLike, ocr: OCR):
    try:
        img = crop(img, RECTANGLES["eog_trophy"])
        threshed = cv2.inRange(img, WHITE, WHITE)
        return int(ocr.diff_ocr.get_word(threshed))
    except DiffOCRError:
        return 0
    except ValueError:
        return 0


def get_eog_crit(img: MatLike, ocr: OCR):
    try:
        img = crop(img, RECTANGLES["eog_crit"])
        threshed = cv2.inRange(img, WHITE, WHITE)
        return int(ocr.digits_block.get_word(threshed))
    except DiffOCRError:
        return 0
    except ValueError:
        return 0


def get_eog_winrate(img: MatLike, ocr: OCR):
    try:
        img = crop(img, RECTANGLES["eog_winrate"])
        threshed = cv2.inRange(img, WHITE, WHITE)
        return int(ocr.diff_ocr.get_word(threshed))
    except DiffOCRError:
        return 0
    except ValueError:
        return 0


def get_eog_total_damage(img: MatLike, ocr: OCR) -> str | None:
    # get total damage dealt by our deck
    # ref [rr\assets\test_images\eog1.png]
    try:
        total_damage = crop(img, RECTANGLES["eog_damage_dealt"])
        threshed = cv2.inRange(total_damage, WHITE, WHITE)
        return ocr.damage.get_word(threshed)
    except ValueError:
        return None
