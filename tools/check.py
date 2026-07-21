from rr.constants import ASSETS_DIR
from rr.vision.units import get_all_unit_names


def main():
    units = set(get_all_unit_names())  # in game units images
    count = 0
    valid = 0
    for p in (ASSETS_DIR / "units50x50").glob("*.png"):
        count += 1
        unit_name = p.stem
        if unit_name in units:
            valid += 1
        else:
            print(f"{unit_name} in game asset is missing.")
    print(f"Total units: {count}, Units with in-game assets: {valid}")


if __name__ == "__main__":
    main()
