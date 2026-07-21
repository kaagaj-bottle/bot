import cv2
from cv2.typing import MatLike

from rr.constants import (
    CURRENCY_ICONS_DIR,
    FACTION_CORES,
    MAGIC_BELLS_COLOR,
    RUNE_KEYS_COLOR,
    STRIP_DIGITS,
    WHITE,
)
from rr.labels import RECTANGLES
from rr.vision.exceptions import NoMatchingTemplateError, TemplateNotFound
from rr.vision.ocr import OCR
from rr.vision.texts import get_text_by_rect
from rr.vision.types import FactionCores, Rect
from rr.vision.utils import crop, in_range_loose


def get_currency_by_rect(
    img: MatLike, rect: Rect, ocr: OCR, color: MatLike = WHITE, threshold: int = 2
):
    x, y, w, h = rect
    cropped_img: MatLike = img[y : y + h, x : x + w]
    threshed_img = in_range_loose(cropped_img, color, threshold)
    txt = ocr.digits_block.get_word(threshed_img)
    return int(txt) if txt.isdigit() else 0


def get_crystals(img: MatLike, ocr: OCR):
    return get_currency_by_rect(img, RECTANGLES["crystals"], ocr)


def get_gold(img: MatLike, ocr: OCR):
    return get_currency_by_rect(img, RECTANGLES["gold"], ocr)


def get_magic_dust(img: MatLike, ocr: OCR):
    return get_currency_by_rect(img, RECTANGLES["magic_dust"], ocr)


def get_magic_bells(img: MatLike, ocr: OCR):
    return get_currency_by_rect(
        img, RECTANGLES["magic_bells"], ocr, color=MAGIC_BELLS_COLOR
    )


def get_player_id(img: MatLike) -> str:
    rect = RECTANGLES["player_id"]
    x, y, w, h = rect
    threshed_img = in_range_loose(img[y : y + h, x : x + w], WHITE, 30)
    text = get_text_by_rect(threshed_img, (0, 0, w, h))
    return text.value.strip()


def get_is_currencies_screen(img: MatLike):
    img = crop(img, RECTANGLES["currencies_toggle"])
    img = cv2.inRange(img, WHITE, WHITE)
    # if there are exactly 71 pixel then it means that the currencies screen is open
    # close currencies screen has 72 white pixels
    return cv2.countNonZero(img) == 71


def get_template(name: str) -> MatLike:
    path = CURRENCY_ICONS_DIR / f"{name}.png"
    if not path.exists():
        raise TemplateNotFound(f'Template "{name}" not found at {path}')
    template = cv2.imread(str(path), cv2.IMREAD_COLOR)
    return template


def find_template(img: MatLike, name: str, threshold: float = 0.6):
    """Find template in image. Returns (x, y) or None if not matched."""
    template = get_template(name)
    result = cv2.matchTemplate(img, template, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(result)
    if max_val >= threshold:
        return max_loc
    raise NoMatchingTemplateError(f'Template for "{name}" not found.')


def get_currencies(img: MatLike, icon_name: str, ocr: OCR) -> int:
    loc = find_template(img, icon_name)
    x, y = loc
    rect = (x + 30, y + 15, 145, 25)
    value = get_currency_by_rect(img, rect, ocr, RUNE_KEYS_COLOR)
    # Strip max digits for items with "current/max" format
    # e.g. "4/6" reads as "46", strip 1 → "4"
    # e.g. "0/600" reads as "0600" → int = 600, len=3 == strip_count → value is 0
    if icon_name in STRIP_DIGITS and value > 0:
        strip_count = STRIP_DIGITS[icon_name]
        value_str = str(value)
        if len(value_str) == strip_count:
            return 0
        elif len(value_str) > strip_count:
            return int(value_str[:-strip_count])
    return value


def get_faction_cores(img: MatLike, ocr: OCR) -> FactionCores:
    result: dict[str, int] = {}
    for icon_name in FACTION_CORES:
        loc = find_template(img, icon_name)
        x, y = loc
        # Number is above the core icon
        rect = (x - 5, y - 40, 55, 30)
        value = get_currency_by_rect(img, rect, ocr, WHITE)
        # Extract faction key from icon name (e.g., "fa_core" -> "fa")
        key = icon_name.replace("_core", "")
        result[key] = value
    return FactionCores(**result)
