"""
This module generates 50x50 assets from 250x250 assets
The high resolution assets is extracted from rush royale's data
but the bot uses 50x50 assets for faster load time and smaller
deployment archive
"""

from glob import glob

import cv2

from rr.constants import ASSETS_DIR


def main():
    for path in glob(str(ASSETS_DIR / "units250x250" / "*.png")):
        img = cv2.imread(path, cv2.IMREAD_UNCHANGED)
        img = cv2.resize(img, (50, 50), interpolation=0)
        cv2.imwrite(path.replace("250x250", "50x50"), img)


if __name__ == "__main__":
    main()
