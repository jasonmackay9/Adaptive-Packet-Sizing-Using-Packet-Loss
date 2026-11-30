from pathlib import Path
import matplotlib.pyplot as plt

from loss_profiles import calculate_expected_goodputs

PACKET_SIZES = [1200, 1300, 1400, 1492, 1500]
SAMPLE_SIZES = [100, 250, 500, 1000]
BANDWIDTH = 10_000_000

LOSS_PROBABILITIES = {
    1200: 0.03,
    1300: 0.002,
    1400: 0.03,
    1492: 0.03,
    1500: 0.015
}

def calculate_overall_goodput(expected_goodputs, selected_size,
                              sample_size, num_packets):
    exploration_time = 0
    exploration_delivered_bits = 0

    for size in PACKET_SIZES:
        transmission_time = sample_size * size * 8 / BANDWIDTH

        exploration_time += transmission_time
        exploration_delivered_bits += (
            expected_goodputs[size] * transmission_time
        )

    steady_state_time = num_packets * selected_size * 8 / BANDWIDTH

    steady_state_delivered_bits = (
        expected_goodputs[selected_size] * steady_state_time
    )

    return (
        exploration_delivered_bits + steady_state_delivered_bits
    ) / (
        exploration_time + steady_state_time
    )

def calculate_break_even(expected_goodputs, selected_size, sample_size):
    baseline_goodput = expected_goodputs[1500]
    steady_state_goodput = expected_goodputs[selected_size]

    if steady_state_goodput <= baseline_goodput:
        return None

    exploration_deficit = 0

    for size in PACKET_SIZES:
        transmission_time = sample_size * size * 8 / BANDWIDTH

        exploration_deficit += (
            baseline_goodput - expected_goodputs[size]
        ) * transmission_time

    if exploration_deficit < 0:
        return 0

    improvement_per_packet = (
        steady_state_goodput - baseline_goodput
    ) * selected_size * 8 / BANDWIDTH

    return int(exploration_deficit / improvement_per_packet) + 1

if __name__ == "__main__":
    expected_goodputs = calculate_expected_goodputs(LOSS_PROBABILITIES)

    selected_size = max(
        expected_goodputs,
        key = expected_goodputs.get
    )

    baseline_goodput = expected_goodputs[1500]

    packet_counts = range(0, 30_001, 100)

    fig, ax = plt.subplots(figsize = (9, 5))

    print(f"Optimal packet size: {selected_size} B")

    for sample_size in SAMPLE_SIZES:
        improvements = []

        for num_packets in packet_counts:
            overall_goodput = calculate_overall_goodput(
                expected_goodputs = expected_goodputs,
                selected_size = selected_size,
                sample_size = sample_size,
                num_packets = num_packets
            )

            improvement = (
                (overall_goodput - baseline_goodput)
                / baseline_goodput
            ) * 100

            improvements.append(improvement)

        break_even = calculate_break_even(
            expected_goodputs = expected_goodputs,
            selected_size = selected_size,
            sample_size = sample_size
        )

        print(f"{sample_size} samples: {break_even} packets to break even")

        ax.plot(
            packet_counts,
            improvements,
            label = f"{sample_size} samples"
        )

    ax.axhline(y = 0, color = "black", linestyle = "--")

    ax.set_title("Impact of Exploration Overhead on Overall Goodput")
    ax.set_xlabel("Packets transmitted after exploration")
    ax.set_ylabel("Theoretical overall goodput improvement (%)")
    ax.grid(True, alpha = 0.3)
    ax.legend()

    fig.tight_layout()

    output_dir = Path(__file__).resolve().parent / "figures"
    output_dir.mkdir(parents = True, exist_ok = True)

    fig.savefig(output_dir / "exploration_overhead.png", dpi = 300)

    plt.show()