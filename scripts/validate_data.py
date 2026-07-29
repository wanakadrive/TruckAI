from pathlib import Path
import csv
import cv2


DATASET_ROOT = Path("dataset")


def validate_episode(path):

    print(f"\nChecking {path.name}")

    metadata = path / "metadata.json"
    observations = path / "observations.csv"

    if not metadata.exists():
        print("  ✗ Missing metadata.json")
        return False

    if not observations.exists():
        print("  ✗ Missing observations.csv")
        return False

    left = path / "left"
    center = path / "center"
    right = path / "right"

    if not left.exists():
        print("  ✗ Missing left folder")
        return False

    if not center.exists():
        print("  ✗ Missing center folder")
        return False

    if not right.exists():
        print("  ✗ Missing right folder")
        return False

    with open(observations) as f:
        reader = csv.DictReader(f)

        rows = list(reader)

    expected = len(rows)

    left_files = list(left.glob("*.png"))
    center_files = list(center.glob("*.png"))
    right_files = list(right.glob("*.png"))

    if len(left_files) != expected:
        print("  ✗ Left image count mismatch")
        return False

    if len(center_files) != expected:
        print("  ✗ Center image count mismatch")
        return False

    if len(right_files) != expected:
        print("  ✗ Right image count mismatch")
        return False

    for row in rows:

        for folder, key in [
            (left, "left_image"),
            (center, "center_image"),
            (right, "right_image"),
        ]:

            image = folder / row[key]

            if not image.exists():

                print(f"  ✗ Missing {image.name}")

                return False

            if cv2.imread(str(image)) is None:

                print(f"  ✗ Corrupt {image.name}")

                return False

    print(f"  ✓ {expected} frames verified")

    return True


def main():

    episodes = sorted(
        p for p in DATASET_ROOT.iterdir()
        if p.is_dir()
    )

    passed = 0

    for episode in episodes:

        if validate_episode(episode):

            passed += 1

    print("\n==============================")
    print(f"Passed : {passed}")
    print(f"Failed : {len(episodes)-passed}")
    print("==============================")


if __name__ == "__main__":
    main()