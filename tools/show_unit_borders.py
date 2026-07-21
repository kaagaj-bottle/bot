import cv2

from rr.constants import ASSETS_DIR
from rr.vision.ranks import get_rank_border_color
from rr.vision.utils import get_color_as_img


def main():
    for path in (ASSETS_DIR / "units").glob("*/*.png"):
        img = cv2.imread(str(path))
        color = get_rank_border_color(path)
        color = get_color_as_img(color)
        cv2.imshow("color", color)
        cv2.imshow("img", img)
        key = cv2.waitKey(0)
        if key == ord("q"):
            break


if __name__ == "__main__":
    main()
