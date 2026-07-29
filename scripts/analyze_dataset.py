from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


DATASET_ROOT = Path("dataset")
OUTPUT_DIR = Path("analysis_results")


def load_dataset():

    csv_files = list(
        DATASET_ROOT.glob("episode_*/observations.csv")
    )

    if not csv_files:
        raise RuntimeError(
            "No observation files found."
        )

    print(f"[INFO] Found {len(csv_files)} episodes.")

    dataframes = []

    for csv in csv_files:

        print(f"[INFO] Loading {csv}")

        df = pd.read_csv(csv)

        df["episode"] = csv.parent.name

        dataframes.append(df)

    dataset = pd.concat(
        dataframes,
        ignore_index=True
    )

    print(
        f"[INFO] Loaded {len(dataset)} observations."
    )

    return dataset



def save_histogram(
    data,
    column,
    title,
    xlabel,
    filename
):

    plt.figure(figsize=(10, 5))

    plt.hist(
        data[column],
        bins=50
    )

    plt.title(title)

    plt.xlabel(xlabel)

    plt.ylabel("Frames")

    plt.grid(True)

    plt.savefig(
        OUTPUT_DIR / filename,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()



def save_line_plot(
    data,
    column,
    title,
    ylabel,
    filename
):

    plt.figure(figsize=(12, 5))

    plt.plot(
        data[column]
    )

    plt.title(title)

    plt.xlabel("Frame")

    plt.ylabel(ylabel)

    plt.grid(True)

    plt.savefig(
        OUTPUT_DIR / filename,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()



def save_scatter(
    df,
    x,
    y,
    title,
    xlabel,
    ylabel,
    filename
):

    plt.figure(figsize=(8, 6))

    plt.scatter(
        df[x],
        df[y],
        s=2
    )

    plt.title(title)

    plt.xlabel(xlabel)

    plt.ylabel(ylabel)

    plt.grid(True)

    plt.savefig(
        OUTPUT_DIR / filename,
        dpi=300,
        bbox_inches="tight"
    )

    plt.close()



def main():

    OUTPUT_DIR.mkdir(
        exist_ok=True
    )


    df = load_dataset()


    print("\n========== Statistics ==========")

    print(
        df[
            [
                "steering",
                "throttle",
                "brake",
                "speed"
            ]
        ].describe()
    )


    total = len(df)


    stopped = (
        df["speed"] < 1
    ).sum()


    braking = (
        df["brake"] > 0.1
    ).sum()


    accelerating = (
        df["throttle"] > 0.8
    ).sum()


    print("\n========== Driving Behaviour ==========")

    print(
        f"Stopped frames    : {stopped} "
        f"({stopped / total * 100:.2f}%)"
    )

    print(
        f"Braking frames    : {braking} "
        f"({braking / total * 100:.2f}%)"
    )

    print(
        f"High throttle     : {accelerating} "
        f"({accelerating / total * 100:.2f}%)"
    )

    print(
        "======================================"
    )


    # Steering distribution

    save_histogram(
        df,
        "steering",
        "Steering Distribution",
        "Steering Value",
        "steering_distribution.png"
    )


    # Throttle distribution

    save_histogram(
        df,
        "throttle",
        "Throttle Distribution",
        "Throttle Value",
        "throttle_distribution.png"
    )


    # Brake distribution

    save_histogram(
        df,
        "brake",
        "Brake Distribution",
        "Brake Value",
        "brake_distribution.png"
    )


    # Speed profile

    save_line_plot(
        df,
        "speed",
        "Vehicle Speed Over Dataset",
        "Speed (km/h)",
        "speed_profile.png"
    )


    # Steering vs speed

    save_scatter(
        df,
        "speed",
        "steering",
        "Steering vs Speed",
        "Speed (km/h)",
        "Steering",
        "steering_vs_speed.png"
    )


    print(
        "\n[INFO] Analysis complete."
    )

    print(
        f"[INFO] Results saved to: {OUTPUT_DIR}"
    )


if __name__ == "__main__":
    main()