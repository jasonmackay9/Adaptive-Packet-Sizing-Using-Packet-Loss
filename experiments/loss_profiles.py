from pathlib import Path
import matplotlib.pyplot as plt
import sys
import random
import statistics

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "Simulation"))

from network import Network
from run_simulation import generate_loss_probabilities, run_experiment

PACKET_SIZES = [1200, 1300, 1400, 1492, 1500]
NUM_PROFILES = 1000
SAMPLE_SIZES = [50, 100, 250, 500, 750, 1000]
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

def calculate_confidence_interval(values):
    if len(values) < 2:
        return None, None

    mean = statistics.mean(values)
    standard_deviation = statistics.stdev(values)
    standard_error = standard_deviation / len(values)**0.5

    margin_of_error = 1.96 * standard_error

    return (
        mean - margin_of_error,
        mean + margin_of_error
    )

def summarize_loss_profiles(results):
    summaries = []

    profile_types = [
        "increasing",
        "constant",
        "decreasing",
        "non_monotonic"
    ]

    for profile_type in profile_types:
        for sample_size in SAMPLE_SIZES:
            group = [
                result for result in results
                if result["profile_type"] == profile_type
                and result["sample_size"] == sample_size
            ]

            num_trials = len(group)

            baseline_optimal_trials = [
                result for result in group
                if result["optimal_size"] == 1500
            ]

            num_baseline_optimal = len(baseline_optimal_trials)

            overall_ci_lower, overall_ci_upper = calculate_confidence_interval([
                result["overall_improvement"]
                for result in group
            ])

            theoretical_overall_ci_lower, theoretical_overall_ci_upper = calculate_confidence_interval([
                result["theoretical_overall_improvement"]
                for result in group
            ])

            summaries.append({
                "profile_type": profile_type,
                "sample_size": sample_size,
                "num_trials": num_trials,
                "mean_steady_state_improvement": statistics.mean(
                    result["steady_state_improvement"]
                    for result in group
                ),
                "mean_theoretical_steady_state_improvement": statistics.mean(
                    result["theoretical_steady_state_improvement"]
                    for result in group
                ),
                "mean_overall_improvement": statistics.mean(
                    result["overall_improvement"]
                    for result in group
                ),
                "mean_theoretical_overall_improvement": statistics.mean(
                    result["theoretical_overall_improvement"]
                    for result in group
                ),
                "optimal_selection_rate": (
                    sum(result["optimal_selection"] for result in group)
                    / num_trials
                ) * 100,
                "num_baseline_optimal": num_baseline_optimal,
                "unnecessary_switch_rate": (
                    sum(result["unnecessary_switch"] for result in baseline_optimal_trials)
                    / num_baseline_optimal
                ) * 100 if num_baseline_optimal > 0 else None,
                "mean_regret": statistics.mean(
                    result["regret"] for result in group
                ),
                "positive_theoretical_overall_improvement_rate": (
                    sum(
                        result["theoretical_overall_improvement"] > 0
                        for result in group
                    ) / num_trials
                ) * 100,
                "detrimental_selection_rate": (
                    sum(
                        result["theoretical_steady_state_improvement"] < 0
                        for result in group
                    ) / num_trials
                ) * 100,
                "overall_ci_lower": overall_ci_lower,
                "overall_ci_upper": overall_ci_upper,
                "theoretical_overall_ci_lower": theoretical_overall_ci_lower,
                "theoretical_overall_ci_upper": theoretical_overall_ci_upper
            })

    return summaries

def plot_loss_profile_metric(summaries, metric, title, ylabel, filename, scale = 1):
    profile_types = {
        "increasing": "Increasing",
        "constant": "Constant",
        "decreasing": "Decreasing",
        "non_monotonic": "Non-monotonic"
    }

    fig, ax = plt.subplots(figsize = (9, 5))

    for profile_type, label in profile_types.items():
        group = [
            summary for summary in summaries
            if summary["profile_type"] == profile_type
        ]

        group.sort(key = lambda summary: summary["sample_size"])

        sample_sizes = [
            summary["sample_size"]
            for summary in group
        ]

        values = [
            summary[metric] / scale
            for summary in group
        ]

        ax.plot(
            sample_sizes,
            values,
            marker = "o",
            linewidth = 2,
            label = label
        )

    ax.set_title(title)
    ax.set_xlabel("Exploration samples per packet size")
    ax.set_ylabel(ylabel)
    ax.set_xticks(SAMPLE_SIZES)
    ax.axhline(y = 0, color = "black", linestyle = "--", linewidth = 1, alpha = 0.7)
    ax.grid(True, alpha = 0.3)
    ax.legend()

    fig.tight_layout()

    output_dir = Path(__file__).resolve().parent / "figures"
    output_dir.mkdir(parents = True, exist_ok = True)

    output_path = output_dir / filename
    fig.savefig(output_path, dpi = 300)

    print(f"Figure saved to: {output_path}")

if __name__ == "__main__":
    results = evaluate_loss_profiles(num_profiles = NUM_PROFILES)
    summaries = summarize_loss_profiles(results)

    for summary in summaries:
        print(
            f"\n{summary['profile_type'].upper()}, "
            f"{summary['sample_size']} samples"
        )

        print(f"Mean observed steady-state improvement: {summary['mean_steady_state_improvement']:.4f}%")
        print(f"Mean theoretical steady-state improvement: {summary['mean_theoretical_steady_state_improvement']:.4f}%")
        print(f"Mean observed overall improvement: {summary['mean_overall_improvement']:.4f}%")
        print(f"Mean theoretical overall improvement: {summary['mean_theoretical_overall_improvement']:.4f}%")
        print(f"Optimal selection rate: {summary['optimal_selection_rate']:.2f}%")
        print(f"Mean regret: {summary['mean_regret'] / 1_000_000:.4f} Mbps")
        print(f"Detrimental selection rate: {summary['detrimental_selection_rate']:.2f}%")
        print(f"Positive theoretical overall improvement rate: {summary['positive_theoretical_overall_improvement_rate']:.2f}%")

        if summary["unnecessary_switch_rate"] is not None:
            print(f"Unnecessary switch rate: {summary['unnecessary_switch_rate']:.2f}%")
        else:
            print("Unnecessary switch rate: N/A")

    print(f"\nTotal trials: {len(results)}")
    print(f"Total configurations: {len(summaries)}")

    plot_loss_profile_metric(
    summaries = summaries,
    metric = "mean_theoretical_overall_improvement",
    title = "Overall Goodput Improvement by Loss Profile",
    ylabel = "Mean theoretical overall improvement (%)",
    filename = "loss_profile_overall_improvement.png"
    )

    plt.show()