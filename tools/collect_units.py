import argparse
import glob
from pathlib import Path
from typing import List

import cv2
from cv2.typing import MatLike

from rr.vision.units import get_unit_rect_list


def mouse_cb(
    event: int,
    mouse_x: int,
    mouse_y: int,
    flags: int,
    param: tuple[MatLike, str],
) -> None:
    rects = get_unit_rect_list()
    img, file_path = param
    file_name = Path(file_path).stem
    if event == cv2.EVENT_LBUTTONDOWN:  # Left mouse button clicked
        for r in rects:
            x, y, w, h = r
            if x <= mouse_x <= x + w and y <= mouse_y <= y + h:
                cropped_img: MatLike = img[y : y + h, x : x + w]
                output_path = f"unit_{file_name}_{x}_{y}.png"
                cv2.imwrite(output_path, cropped_img)
                print(f"Exported unit to {output_path}")


def main(file_patterns: List[str]):
    for pattern in file_patterns:
        for file_path in glob.glob(pattern):
            img = cv2.imread(file_path)
            display_img = img.copy()
            rects = get_unit_rect_list()
            for rect in rects:
                x, y, w, h = rect
                cv2.rectangle(display_img, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.imshow("img", display_img)
            cv2.setMouseCallback("img", mouse_cb, (img, file_path))  # type: ignore
            cv2.setWindowTitle("img", "Click on a rectangle to export the unit")
            key = cv2.waitKey(0)
            if key == ord("q"):
                return


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("images", nargs="+")
    args = parser.parse_args()
    main(args.images)
