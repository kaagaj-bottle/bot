import json

from rr.constants import ASSETS_DIR


def get_is_profanity(text: str):
    with open(ASSETS_DIR / "bad_words.json") as fp:
        data = json.load(fp)
        for word in data:
            if word in text:
                return True
    return False


def remove_profanity(text: str) -> str:
    if not get_is_profanity(text):
        return text
    with open(ASSETS_DIR / "bad_words.json") as fp:
        data = json.load(fp)
        for word in data:
            text = text.replace(word, "")
    return remove_profanity(text)
