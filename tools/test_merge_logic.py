import glob
from argparse import ArgumentParser

import cv2

from rr.utils.merge_logic import get_good_merges
from rr.vision.connected_units import draw_connected_units, get_connected_units
from rr.vision.merges import draw_merges, get_merges
from rr.vision.ocr import OCR
from rr.vision.unit_mana_level import get_unit_mana_level
from rr.vision.units import draw_units, get_all_units


def main():
    parser = ArgumentParser()
    parser.add_argument("images", nargs="+")
    parser.add_argument("ideal_count_0", type=int)
    parser.add_argument("ideal_count_1", type=int)
    parser.add_argument("ideal_count_2", type=int)
    parser.add_argument("ideal_count_3", type=int)
    parser.add_argument("ideal_count_4", type=int)
    args = parser.parse_args()
    ocr = OCR()
    for pattern in args.images:
        for file_path in glob.glob(pattern):
            img = cv2.imread(file_path)
            unit_choices = get_unit_mana_level(img, ocr)  # TODO: slow
            if len(unit_choices) != 5:
                print(f"Skipping {file_path}...")
                continue
            unit_choices = [u.unit_name for u in unit_choices]
            ideal_count = {
                unit_choices[0]: args.ideal_count_0,
                unit_choices[1]: args.ideal_count_1,
                unit_choices[2]: args.ideal_count_2,
                unit_choices[3]: args.ideal_count_3,
                unit_choices[4]: args.ideal_count_4,
            }
            all_units = get_all_units(img, unit_choices)
            merges = get_merges(all_units)
            merges = get_good_merges(all_units, merges, ideal_count)
            chain = get_connected_units(all_units, ["engineer", "portal_keeper"])
            draw_units(img, all_units)
            draw_connected_units(img, chain)
            if merges:
                best_merge = merges[0]
                print(f"Merge priority: {best_merge[1]}")
                draw_merges(img, [best_merge[0]])
            cv2.imshow("img", img)
            key = cv2.waitKey(0)
            if key == ord("q"):
                return


if __name__ == "__main__":
    main()
