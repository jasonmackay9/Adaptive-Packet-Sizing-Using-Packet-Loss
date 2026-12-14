# Adaptive Packet Sizing Using Packet Loss

**CSC 466 — Advanced Computer Networks**  
**University of Victoria**  
**Jason MacKay**

## Project Overview

This project investigates whether packet-loss observations can be used to select more efficient packet sizes to improve network goodput.

Datagram Packetization Layer Path MTU Discovery (DPLPMTUD) is used to determine the maximum usable packet size along a network path. However, the largest usable packet size may not always provide the highest goodput if larger packets experience higher loss probabilities.

To investigate this, a proposed packet-sizing mechanism called **POTU (Path Optimal Transmission Unit)** was developed. POTU estimates packet-loss probabilities for different packet sizes and uses these observations to select a packet size expected to improve goodput.

QUIC and DPLPMTUD provided the motivation for this project, but POTU was implemented and evaluated through a standalone Python-based simulation under controlled network conditions. The project does not implement POTU directly within QUIC.

The project investigates the conditions under which adaptive packet sizing can be beneficial, the effectiveness of different exploration strategies, adaptation to changing network conditions, and the trade-off between exploration overhead and packet-size selection accuracy.

## Project Documentation

The complete research methodology, implementation details, experimental results, theoretical analyses, limitations, and conclusions are presented in the final report.

**[Read the Final Report](docs/Final%20report.pdf)**

The following documents provide a chronological record of the project's development:

| Document | Description |
|---|---|
| [Initial Project Proposal](docs/Proposal.pdf) | Initial research motivation, objectives, and proposed methodology. |
| [Updated Project Proposal](docs/Updated%20Proposal.pdf) | Revised research direction and proposed approach. |
| [Midterm Project Update](docs/midterm%20project%20update.pdf) | Initial implementation, experimental methodology, preliminary results, and planned investigations. |
| [Final Report](docs/Final%20report.pdf) | Complete research findings, experimental evaluation, theoretical analyses, and conclusions. |

## Project Structure

```text
Adaptive-Packet-Sizing-Using-Packet-Loss/
├── .vscode/
│   └── settings.json
├── Simulation/
│   ├── network.py
│   ├── potu.py
│   ├── run_simulation.py
│   ├── test_network.py
│   └── test_potu.py
├── experiments/
│   ├── results/
│   │   └── random_profiles.csv
│   ├── figures/
│   │   ├── exploration_regret.png
│   │   ├── expected_goodput.png
│   │   ├── random_profiles_histogram.png
│   │   ├── loss_profile_overall_improvement.png
│   │   ├── loss_thresholds.png
│   │   └── exploration_overhead.png
│   ├── plot_exploration.py
│   ├── random_profiles.py
│   ├── plot_goodput.py
│   ├── loss_profiles.py
│   ├── plot_loss_thresholds.py
│   └── exploration_overhead.py
├── docs/
│   ├── Proposal.pdf
│   ├── Updated Proposal.pdf
│   ├── midterm project update.pdf
│   └── Final report.pdf
├── .gitignore
├── PROJECT_LOG.md
└── README.md
```

### Simulation Files

| File | Description |
|---|---|
| `network.py` | Implements the simulated network, including bandwidth, packet overhead, packet-loss probabilities, and transmission outcomes. |
| `potu.py` | Implements POTU's packet-loss estimation, exploration, expected-goodput calculations, and packet-size selection. |
| `run_simulation.py` | Runs the experiments, compares POTU with the fixed maximum-size baseline, and reports goodput results. |
| `test_network.py` | Contains unit tests for the simulated network. |
| `test_potu.py` | Contains unit tests for POTU's behaviour. |

The `.vscode/` directory contains workspace-specific VS Code settings, while `.gitignore` specifies files that Git should exclude from version control.

### Experimental Results and Visualizations

The `experiments/` directory contains Python scripts used to conduct additional experiments and generate figures for the project's evaluation. These include theoretical expected-goodput comparisons, experiments using randomly generated packet-loss profiles, comparisons of sequential and interleaved exploration strategies, evaluations under different relationships between packet size and packet loss, theoretical packet-size threshold analysis, and exploration overhead analysis.

The `results/` subdirectory stores experimental data in CSV format, while the `figures/` subdirectory contains generated plots used throughout the project's evaluation and research documentation.

The plotting scripts use Matplotlib, which must be installed separately. The core simulation and unit tests use Python's standard library.

### Research Documentation

The `docs/` directory contains the initial project proposal, updated project proposal, midterm project update, and final research report.

## Simulation Implementation

The simulation models a network with configurable bandwidth, packet overhead, and packet-loss probabilities for different packet sizes.

POTU initially explores the available packet sizes by transmitting packets and recording whether they are successfully delivered. It uses these observations to estimate the loss probability and expected goodput of each candidate size.

Once sufficient observations have been collected, POTU selects a packet size if its estimated goodput exceeds that of the current size by a configurable improvement threshold.

The simulation compares POTU against a baseline that always transmits at the maximum permitted packet size.

The simulation also supports sequential and interleaved exploration strategies, alternating periods of network congestion, and changes in packet-loss probabilities. POTU can repeat its exploration process following a simulated network path change to select a new packet size based on updated observations.

### Initial Experimental Configuration (Baseline Comparison)

| Parameter | Value |
|---|---|
| Candidate packet sizes | 1200, 1300, 1400, 1492, 1500 bytes |
| Packet-loss probabilities | 0.1%, 0.2%, 0.5%, 1%, 3% |
| Network bandwidth | 10 Mbps |
| Packet overhead | 50 bytes |
| Exploration samples | 100 per packet size |
| Improvement threshold | 0.5% |
| Post-exploration transmissions | 10,000 packets |
| Trials | 100 |

These packet-loss probabilities are hypothetical and are used to investigate scenarios where larger packets experience higher loss rates.

## Running the Simulation

The core simulation uses Python's standard library. Generating experimental figures additionally requires Matplotlib.

To install Matplotlib:

```bash
python -m pip install matplotlib
```

From the repository's root directory, run:

```bash
python Simulation/run_simulation.py
```

To run the unit tests:

```bash
python -m unittest discover -s Simulation -p "test_*.py"
```

Depending on your Python installation, you may need to use `py` instead of `python` on Windows.

## Experimental Results

### Initial Goodput Comparison

In the initial experiment, POTU achieved an average steady-state goodput improvement of approximately **1.98%** and an average overall improvement of approximately **1.97%** compared with the fixed maximum-size baseline.

These results were obtained across 100 trials using different random seeds.

Although the theoretical optimal packet size under the initial loss probabilities is 1300 bytes, POTU does not consistently select this size. This highlights the importance of exploration sample size and the reliability of packet-loss estimates.

These results apply only to the assumed network conditions.

### Randomized Packet-Loss Profiles

Additional experiments evaluated POTU across 1,000 randomly generated increasing packet-loss profiles.

With 100 exploration samples per candidate packet size, POTU achieved an average steady-state goodput improvement of 0.80% and an average overall improvement of 0.79%. Increasing exploration to 1,000 samples improved these results to **1.08%** and **0.93%**, respectively.

### Sequential and Interleaved Exploration

Sequential and interleaved exploration strategies were compared under congestion intervals of 50, 100, and 500 transmissions, using an additional 5-percentage-point packet-loss probability during congested periods.

Across 15 configurations, interleaved exploration achieved lower average goodput regret in 10 cases, while sequential exploration performed better in five. Increasing the number of exploration samples generally reduced regret, although neither strategy consistently outperformed the other.

### Adaptation to Changing Network Conditions

To investigate adaptation to changing network conditions, a controlled path-change experiment was conducted across 1,000 random seeds.

Following a change in packet-loss probabilities and explicitly triggered re-exploration, POTU selected a smaller packet size in **987 of 1,000 trials (98.7%)** and selected the theoretical goodput-optimal size of 1300 bytes in **680 trials (68.0%)**.

### Evaluation Under Different Packet-Loss Profiles

Further experiments evaluated POTU under increasing, constant, decreasing, and non-monotonic packet-loss profiles.

Across **24,000 trials**, POTU achieved positive mean theoretical overall goodput improvements under increasing and non-monotonic loss profiles, while constant and decreasing loss profiles resulted in negative mean theoretical overall improvements.

Using 500 exploration samples per candidate packet size, POTU achieved mean theoretical overall goodput improvements of approximately 0.93% and 0.45% under increasing and non-monotonic loss profiles, respectively.

Increasing exploration beyond 500 samples provided negligible additional overall improvement under increasing loss profiles and reduced overall improvement under non-monotonic loss profiles.

![Overall Goodput Improvement Across Packet-Loss Profiles](experiments/figures/loss_profile_overall_improvement.png)

## Theoretical Analysis

### Lower Bound on Potentially Beneficial Packet Sizes

A theoretical analysis was conducted to determine the minimum potentially beneficial packet size based on the path MTU, packet overhead, baseline packet-loss probability, and required goodput improvement.

This establishes a theoretical lower bound that could be used to restrict the range of packet sizes explored by POTU, potentially reducing unnecessary exploration overhead.

![Theoretical Packet-Size Lower Bound](experiments/figures/loss_thresholds.png)

### Exploration Overhead and Break-Even Analysis

Exploration overhead was investigated by calculating theoretical overall goodput for different numbers of post-exploration transmissions under a fixed loss profile.

The results demonstrated that larger exploration sample sizes require more subsequent packet transmissions to compensate for exploration overhead, assuming optimal packet-size selection.

![Exploration Overhead Analysis](experiments/figures/exploration_overhead.png)

## Conclusions

The experimental results demonstrate that adaptive packet sizing can improve goodput under certain relationships between packet size and packet-loss probability. However, these improvements are not guaranteed across all network conditions.

The effectiveness of POTU depends on several factors:

- The relationship between packet size and packet-loss probability.
- The accuracy of packet-loss estimates.
- The overhead associated with exploration.
- The duration of subsequent transmission.
- The ability to adapt to changing network conditions.

The results establish the potential of POTU as a complementary mechanism to existing packet-size discovery mechanisms rather than a replacement for DPLPMTUD.

## Simulation Scope and Limitations

The simulation uses a simplified goodput model to isolate the relationship between packet size, packet loss, and transmission efficiency.

QUIC and DPLPMTUD provided the motivation for this project, but POTU was evaluated as a standalone packet-size selection mechanism rather than as part of an existing transport protocol.

The simulation does not model the complete QUIC protocol, including retransmissions and congestion control. Although POTU can repeat its exploration process following a simulated change in network conditions, re-exploration is triggered explicitly rather than automatically.

The purpose of the simulation is to investigate the conditions under which adaptive packet sizing may improve goodput, rather than to demonstrate real-world QUIC performance.

Further research is required to evaluate POTU under real-world network conditions and investigate its integration into existing transport protocols.

## Project Logbook

A chronological record of the project's research, design decisions, implementation, and experimental findings is maintained in the [Project Logbook](PROJECT_LOG.md).

## References

1. Fairhurst, G., Jones, T., Tüxen, M., Rüngeler, I., & Völker, T. (2020). *Packetization Layer Path MTU Discovery for Datagram Transports*. RFC 8899. Internet Engineering Task Force. [RFC 8899](https://www.rfc-editor.org/info/rfc8899)

2. Rust, S., Petto, J., & Scheuermann, B. (2025). *On the Correlation Between Packet Size and Packet Loss on the Internet*. IEEE Network Operations and Management Symposium (NOMS). [IEEE Xplore](https://ieeexplore.ieee.org/document/11073730)