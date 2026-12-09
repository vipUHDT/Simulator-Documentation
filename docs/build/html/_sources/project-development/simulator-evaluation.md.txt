---
author: Connor Nishimoto
---

# Base Simulator Selection

## Abstract
We evaluated 56 simulation platforms against our feature and performance requirements using a Decision Making Matrix (DMM). Candidates were first screened against pass/fail requirements, which narrowed the field to 13 platforms and then to three finalists: Gazebo + ArduPilot, Project AirSim, and Pegasus Sim. The finalists were then scored on weighted criteria using quantitative benchmarks. Project AirSim achieved the highest weighted score (7.90 out of 10, compared with 4.00 for Gazebo + ArduPilot and 3.83 for Pegasus Sim) and was selected as our simulation platform to help narrow the sim-to-real gap.

## Introduction
Before development began, we needed to confirm that our simulation platform could support the project's feature and performance needs. Gazebo was used previously for its easy setup and broad sensor compatibility. While it met our basic needs, its fidelity and performance limited how well results transferred to hardware, so higher-performing alternatives were assessed in order to narrow the sim-to-real gap.

To make the choice objective, we used a DMM. Each platform was first screened against pass/fail requirements (fixed-wing support, open-source licensing, and custom 3D environments), then scored on weighted criteria (spatial resolution fidelity, perceptual similarity, AprilTag position error, minimum rendering specs, and sensor support) using quantitative benchmarks (MTF50 relative error, LPIPS, AprilTag position RMSE, recommended VRAM, and relevant sensor count). The remainder of this document describes the candidates, the criteria and weights, the test results, and the final selection.

## Analysis

### Binary Screening and Filtering
Each simulator was checked against a set of binary criteria. Each criterion was marked **Yes** (supported out of the box), **Int.** (achievable through integration or plugins), or **No** (not supported). Three criteria were treated as hard requirements, and failing any one of them meant immediate elimination:

1. **Fixed-wing support:** the platform must model fixed-wing flight dynamics.
2. **Open source:** the source code must be available, so the platform can be modified and maintained.
3. **Custom 3D environment:** the platform must let us build our own 3D worlds.

| Screening Outcome | Count | Percentage |
|---|---|---|
| Initially screened | 56 | 100% |
| Eliminated: no fixed-wing support | 35 | 62.5% |
| Eliminated: not open source | 6 | 10.7% |
| Eliminated: no custom 3D environment | 2 | 3.6% |
| **Total eliminated** | **43** | **76.8%** |
| **Passed screening** | **13** | **23.2%** |

The remaining simulators were then ranked by how many criteria they supported out of the box. The table below shows the top 10. The score is the number of **Yes** results across all ten binary criteria.

| Simulator | Fixed-Wing | Open Source | Custom 3D Env. | Camera | LiDAR | Wind | ArduPilot | ROS 2 | Multi-UAV | Actively Maintained | Score |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Gazebo + ArduPilot** | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | 10 |
| **Project AirSim** | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | 10 |
| **Pegasus Sim** | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | 10 |
| Cosys-AirSim | Int. | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Unclear | 8 |
| Colosseum (AirSim fork) | Int. | Yes | Yes | Yes | Yes | Yes | Int. | Yes | Yes | No (archived 2026) | 7 |
| FlightGear | Yes | Yes | Yes | Yes | Int. | Yes | Int. | Int. | Int. | Yes | 6 |
| PyFlyt | Yes | Yes | Yes | Yes | Int. | Yes | Int. | Int. | Int. | Yes | 6 |
| Unreal Engine + Custom | Int. | Yes | Yes | Yes | Yes | Yes | Int. | Int. | Int. | N/A (custom build) | 5 |
| Unity + Custom | Int. | Yes | Yes | Yes | Yes | Yes | Int. | Int. | Int. | N/A (custom build) | 5 |
| CRRCSim | Yes | Yes | Yes | Int. | Int. | Yes | Yes | Int. | Int. | No (inactive since 2018) | 5 |

*Bold rows are the three finalists carried forward to weighted scoring.*

Based on these results, three candidates stood out: Gazebo + ArduPilot, Project AirSim, and Pegasus Sim. The goal was to build on an existing platform rather than duplicate work, then tailor it to our specific needs. This minimizes project overhead and gets our simulation environment running quickly while still maximizing accuracy and quality.

### Pairwise Comparison Chart (PCC)
Once the candidates were filtered down, a new set of criteria was defined for further evaluation, and a PCC was used to set the DMM weight for each one. Each criterion (row) was compared against every other criterion (column): a **1** means the row criterion is equal to or more important than the column criterion, and a **0** means it is less important. Each row's total was divided by the overall total (15) to get its weight. From most to least important, the criteria are: spatial resolution fidelity, perceptual similarity, AprilTag position error, minimum rendering specs, and sensor support. This ranking reflects our overall philosophy of prioritizing accuracy while deprioritizing more marginal features.

| Criterion | Spatial Resolution Fidelity | Perceptual Similarity | AprilTag Position Error | Minimum Rendering Specs | Sensor Support | Total | Weight (0-1) | Weight (0-10) |
|---|---|---|---|---|---|---|---|---|
| **Spatial Resolution Fidelity** | 1 | 1 | 1 | 1 | 1 | 5 | 0.33 | 3.33 |
| **Perceptual Similarity** | 0 | 1 | 1 | 1 | 1 | 4 | 0.27 | 2.67 |
| **AprilTag Position Error** | 0 | 0 | 1 | 1 | 1 | 3 | 0.20 | 2.00 |
| **Minimum Rendering Specs** | 0 | 0 | 0 | 1 | 1 | 2 | 0.13 | 1.33 |
| **Sensor Support** | 0 | 0 | 0 | 0 | 1 | 1 | 0.07 | 0.67 |
| **Total** | **1** | **2** | **3** | **4** | **5** | **15** | **1.00** | **10.00** |

### Decision Making Matrix (DMM)
Now that the weights are calculated, the simulators were each measured against the five weighted criteria. Each criterion was given a measurable parameter:

| Criterion | Parameter | Better when |
|---|---|---|
| Spatial Resolution Fidelity | MTF50 relative error (%) | Lower |
| Perceptual Similarity | LPIPS (0-1) | Lower |
| AprilTag Position Error | RMSE (meters) | Lower |
| Minimum Rendering Specs | Recommended VRAM (GB) | Lower |
| Sensor Support | Count of relevant sensors (#) | Higher |

For each criterion, the measured magnitudes were converted to a 0-10 score: the best-performing simulator scored 10, the worst scored 0, and the one in between was scaled linearly. Each score was then multiplied by the criterion's weight (0-1) from the PCC to get its value, and the values were summed into a total out of 10.

| Criterion | Weight (0-1) | Parameter | Gazebo + ArduPilot Magnitude | Gazebo + ArduPilot Score (0-10) | Gazebo + ArduPilot Value | Project AirSim Magnitude | Project AirSim Score (0-10) | Project AirSim Value | Pegasus Sim Magnitude | Pegasus Sim Score (0-10) | Pegasus Sim Value |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Spatial Resolution Fidelity** | 0.33 | MTF50 Relative Error (%) | 127.03 | 0.00 | 0.00 | 54.29 | 7.95 | 2.65 | 35.50 | 10.00 | 3.33 |
| **Perceptual Similarity** | 0.27 | LPIPS (0-1) | 0.297384 | 0.00 | 0.00 | 0.149593 | 10.00 | 2.67 | 0.269866 | 1.86 | 0.50 |
| **AprilTag Position Error** | 0.20 | RMSE (meters) | 0.0241 | 10.00 | 2.00 | 0.0340 | 6.50 | 1.30 | 0.0524 | 0.00 | 0.00 |
| **Minimum Rendering Specs** | 0.13 | VRAM (GB) | 6 | 10.00 | 1.33 | 8 | 8.00 | 1.07 | 16 | 0.00 | 0.00 |
| **Sensor Support** | 0.07 | Count (#) | 12 | 10.00 | 0.67 | 8 | 3.33 | 0.22 | 6 | 0.00 | 0.00 |
| **Total** | | | | | **4.00** | | | **7.90** | | | **3.83** |

## Results
Project AirSim scored highest with a total of **7.90**, nearly double Gazebo + ArduPilot (**4.00**) and Pegasus Sim (**3.83**).

- **Project AirSim** was the most consistent performer. It had the best perceptual similarity (LPIPS 0.150) and ranked second on every other criterion, so it never scored 0.
- **Gazebo + ArduPilot** had the lowest AprilTag position error (0.0241 m), the lowest VRAM requirement (6 GB), and the most relevant sensors (12). However, it scored 0 on both image-fidelity criteria, which together carry 60% of the weight.
- **Pegasus Sim** had the best spatial resolution fidelity (35.50% MTF50 error) but scored poorly elsewhere, with the highest AprilTag error (0.0524 m), the highest VRAM requirement (16 GB), and the fewest relevant sensors (6).

## Conclusion
Overall, Project AirSim performed consistently well across all of the tests. One caveat is that most of the tests have inherent error, both from real-world discrepancies and because no single scene file could be shared across all of the simulators. The environments were built to be as identical as possible, but each simulator stores and generates its worlds differently, so the comparison cannot be perfect. In addition, all three finalists are capable platforms that, with enough work, could meet our mission goals. In the end, we chose Project AirSim because of its strong DMM performance, developer tools, and visual user experience.
