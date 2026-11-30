from pathlib import Path
import matplotlib.pyplot as plt

MTU_VALUES = [1280, 1500, 9000]
OVERHEAD = 50
IMPROVEMENT_THRESHOLD = 0.005

def calculate_minimum_packet_size(mtu, loss_probability,
                                  overhead, improvement_threshold = 0):
    denominator = 1 - (
        (1 + improvement_threshold)
        * (mtu - overhead) / mtu
        * (1 - loss_probability)
    )

    if denominator <= 0:
        return None

    minimum_size = int(overhead / denominator) + 1

    if minimum_size >= mtu:
        return None

    return minimum_size

if __name__ == "__main__":
    loss_probabilities = [i / 10_000 for i in range(501)]

    fig, ax = plt.subplots(figsize = (9, 5))

    for mtu in MTU_VALUES:
        minimum_sizes = [
            calculate_minimum_packet_size(
                mtu = mtu,
                loss_probability = loss_probability,
                overhead = OVERHEAD,
                improvement_threshold = IMPROVEMENT_THRESHOLD
            )
            for loss_probability in loss_probabilities
        ]

        ax.plot(
            [p * 100 for p in loss_probabilities],
            minimum_sizes,
            label = f"MTU = {mtu} B"
        )

    ax.set_title("Minimum Potentially Beneficial Packet Size")
    ax.set_xlabel("Packet loss probability at PMTU (%)")
    ax.set_ylabel("Minimum candidate packet size (bytes)")
    ax.grid(True, alpha = 0.3)
    ax.legend()

    fig.tight_layout()

    output_dir = Path(__file__).resolve().parent / "figures"
    output_dir.mkdir(parents = True, exist_ok = True)

    fig.savefig(output_dir / "loss_thresholds.png", dpi = 300)

    plt.show()