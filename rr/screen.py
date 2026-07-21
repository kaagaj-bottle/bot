from bshot import get_image
from cv2.typing import MatLike

from rr.constants import SUPPORTED_RESOLUTIONS
from rr.vision.exceptions import BadResolutionError
from rr.vision.utils import crop
from rr.window.web import get_web_hwnd


def get_web_img(title: str) -> MatLike:
    _, hwnd = get_web_hwnd(title)
    img = get_image(hwnd, method="windll")
    # for some reason browser hwnd extends
    # 7 pixels below the reason
    # that is why cropping of required dimension
    # is being done as of now
    img = crop(img, (0, 0, 480, 800))
    if 0 in img.shape:
        raise BadResolutionError("Image is empty")
    h, w, _ = img.shape
    if (w, h) not in SUPPORTED_RESOLUTIONS:
        raise BadResolutionError(f"Resolution {w}x{h} is not supported.", (w, h))
    return img
