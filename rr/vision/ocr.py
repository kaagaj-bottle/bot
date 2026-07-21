from diff_ocr.ocr import Model
from hash_ocr import AverageHashModel, BlockMeanHashModel
from pydantic import BaseModel

from rr.constants import ASSETS_DIR, OCR_DIR


class TextBox(BaseModel):
    rect: tuple[int, int, int, int]
    text: str


class OCR:
    def __init__(self):
        self.digits_block = BlockMeanHashModel(
            OCR_DIR / "digits.png",
            OCR_DIR / "digits.json",
        )
        self.digits_average = AverageHashModel(
            OCR_DIR / "digits.png",
            OCR_DIR / "digits.json",
        )
        self.damage = BlockMeanHashModel(
            OCR_DIR / "damage.png",
            OCR_DIR / "damage.json",
        )
        self.custom_digits = AverageHashModel(
            OCR_DIR / "custom_digits.png", OCR_DIR / "custom_digits.json"
        )

        self.diff_ocr = Model(ASSETS_DIR / "rr_eog_stats")

        self.card_count = Model(ASSETS_DIR / "card_count")
