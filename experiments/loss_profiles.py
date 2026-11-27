from pathlib import Path
import sys
import random
import csv
import statistics

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "Simulation"))

from network import Network
from run_simulation import generate_loss_probabilities, run_experiment

PACKET_SIZES = [1200, 1300, 1400, 1492, 1500]
NUM_PROFILES = 1000
SAMPLE_SIZES = [100, 1000]
NUM_PACKETS = 10_000
BANDWIDTH = 10_000_000
OVERHEAD = 50

def generate_loss_profiles(packet_sizes, random_generator):
    packet_sizes = sorted(packet_sizes)

    increasing = generate_loss_probabilities(
        packet_sizes = packet_sizes,
        random_generator = random_generator
    )

    loss_values = list(increasing.values())

    average_loss = statistics.mean(loss_values)

    constant = {
        size: average_loss
        for size in packet_sizes
    }

    decreasing = dict(zip(packet_sizes, reversed(loss_values)))

    shuffled_values = loss_values.copy()
    random_generator.shuffle(shuffled_values)

    while (shuffled_values == loss_values
        or shuffled_values == loss_values[::-1]):

        random_generator.shuffle(shuffled_values)

    non_monotonic = dict(zip(packet_sizes, shuffled_values))

    return {
        "increasing": increasing,
        "constant": constant,
        "decreasing": decreasing,
        "non_monotonic": non_monotonic
    }

def calculate_expected_goodputs(loss_probabilities):
    network = Network(
        loss_probabilities = loss_probabilities,
        bandwidth = BANDWIDTH,
        overhead = OVERHEAD
    )

    return {
        size: network.expected_goodput(size)
        for size in loss_probabilities
    }

def calculate_theoretical_overall_goodput(expected_goodputs, selected_size, sample_size):
    exploration_time = 0
    exploration_delivered_bits = 0

    for size in PACKET_SIZES:
        transmission_time = sample_size * size * 8 / BANDWIDTH

        exploration_time += transmission_time
        exploration_delivered_bits += (expected_goodputs[size] * transmission_time)

    steady_state_time = NUM_PACKETS * selected_size * 8 / BANDWIDTH
    steady_state_delivered_bits = (expected_goodputs[selected_size] * steady_state_time)

    total_time = exploration_time + steady_state_time
    total_delivered_bits = (exploration_delivered_bits + steady_state_delivered_bits)

    return total_delivered_bits / total_time

def evaluate_loss_profiles(num_profiles):
    random_generator = random.Random(2026)
    results = []

    for profile_index in range(num_profiles):
        profiles = generate_loss_profiles(
            packet_sizes = PACKET_SIZES,
            random_generator = random_generator
        )

        for profile_type, loss_probabilities in profiles.items():
            expected_goodputs = calculate_expected_goodputs(loss_probabilities)

            optimal_size = max(
                expected_goodputs,
                key = expected_goodputs.get
            )

            for sample_size in SAMPLE_SIZES:
                result = run_experiment(
                    seed = profile_index,
                    loss_probabilities = loss_probabilities,
                    min_samples = sample_size,
                    num_packets = NUM_PACKETS
                )

                selected_size = result["selected_packet_size"]
                theoretical_steady_state_improvement = (
                    (expected_goodputs[selected_size] - expected_goodputs[1500]) / expected_goodputs[1500]
                ) * 100

                theoretical_overall_goodput = calculate_theoretical_overall_goodput(
                    expected_goodputs = expected_goodputs,
                    selected_size = selected_size,
                    sample_size = sample_size
                )

                theoretical_overall_improvement = (
                    (theoretical_overall_goodput - expected_goodputs[1500])
                    / expected_goodputs[1500]
                ) * 100

                regret = (
                    expected_goodputs[optimal_size]
                    - expected_goodputs[selected_size]
                )

                unnecessary_switch = (
                    optimal_size == 1500
                    and selected_size != 1500
                )

                results.append({
                    "profile": profile_index,
                    "profile_type": profile_type,
                    "sample_size": sample_size,
                    "optimal_size": optimal_size,
                    "selected_size": selected_size,
                    "optimal_selection": selected_size == optimal_size,
                    "unnecessary_switch": unnecessary_switch,
                    "regret": regret,
                    "steady_state_improvement": result["steady_state_improvement"],
                    "theoretical_steady_state_improvement": theoretical_steady_state_improvement,
                    "overall_improvement": result["overall_improvement"],
                    "theoretical_overall_improvement": theoretical_overall_improvement,
                    **{
                        f"loss_{size}": loss_probabilities[size]
                        for size in PACKET_SIZES
                    }
                })

    return results

if __name__ == "__main__":
    results = evaluate_loss_profiles(num_profiles = 1)

    for result in results:
        print(
            f"\n{result['profile_type'].upper()}, "
            f"{result['sample_size']} samples"
        )

        print(f"Selected size: {result['selected_size']} B")
        print(f"Optimal size: {result['optimal_size']} B")
        print(f"Regret: {result['regret'] / 1_000_000:.4f} Mbps")
        print(f"Observed steady-state improvement: {result['steady_state_improvement']:.4f}%")
        print(f"Theoretical steady-state improvement: {result['theoretical_steady_state_improvement']:.4f}%")
        print(f"Observed overall improvement: {result['overall_improvement']:.4f}%")
        print(f"Theoretical overall improvement: {result['theoretical_overall_improvement']:.4f}%")

    print(f"\nTotal trials: {len(results)}")