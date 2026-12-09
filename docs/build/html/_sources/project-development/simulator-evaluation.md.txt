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

### Criterion in Depth
Each criterion was tested by recreating the same physical setup in each of the three simulators and comparing the results against real-world captures. The tests are described below in order of weight.

#### Spatial Resolution Fidelity
For the spatial resolution fidelity test, the ISO 12233 resolution chart shown below was captured at 1 m in each simulation environment and in real life, and image sharpness was measured using the Modulation Transfer Function at 50% contrast (MTF50). Pixel intensity values across high-contrast edges were modeled to obtain the edge spread function, which represents the change in brightness across an edge, with its slope indicating sharpness. The edge spread function was differentiated to obtain the line spread function, which was then Fourier transformed to calculate the MTF. Per common convention, the value at 50% contrast was extracted as the overall measure of image sharpness. A higher MTF50 indicates a sharper transition from black to white and therefore greater spatial resolution. Because the goal is to match reality rather than to be as sharp as possible, each simulator's MTF50 was compared against the real-world MTF50 as a relative error (the absolute difference divided by the real-world value), with a lower error indicating a closer match. This metric quantifies how accurately the simulation reproduces high-contrast objects.

![ISO 12233 resolution test chart captured in real life](../_static/iso12233-resolution-chart.png)

![Fitted edge region of interest, edge spread function, and MTF curve with MTF50 = 0.1077 cycles/pixel](../_static/mtf50-esf-plots.png)

#### Perceptual Similarity
For the perceptual similarity test, the same chart and images from the spatial resolution fidelity test were used. The images were analyzed using three different neural networks (AlexNet, VGG16, and SqueezeNet) that extract visual features such as texture, lighting, edges, and pose to calculate the Learned Perceptual Image Patch Similarity (LPIPS) score. The scores from the three networks were averaged to reduce dependence on any single network's feature set. A lower LPIPS score indicates higher perceptual similarity. While MTF50 isolates sharpness, LPIPS captures how similar the overall scene looks to a human observer, quantifying how well the simulation reproduces the appearance of the real world as a whole.

#### AprilTag Position Error
AprilTag position error was tested by capturing 30 images at each 1 m interval from 1 to 12 m. AprilTag detection used OpenCV's implementation to identify the four corners of the marker, and position was estimated using the Infinitesimal Plane-Based Pose Estimation (IPPE) algorithm. These algorithms were selected because OpenCV is a widely adopted library with established AprilTag support. The Root Mean Squared Error (RMSE) was calculated using the equation below. RMSE measures the overall discrepancy between the simulated values and the real-world distances.

$$
\mathrm{RMSE}_{\mathrm{LOO}} = \sqrt{\frac{1}{n}\sum_{i=1}^{n}\left(e_i^{\mathrm{LOO}}\right)^2}
$$

For visualization, leave-one-out (LOO) normalization, shown below, was used to align the simulated values with the real-world values for direct comparison. Here, $y_i$ is the real-world distance, $x_i$ is the simulated distance, $\alpha$ and $\beta$ are the calibration slope and offset, and $h_i$ is the leverage of point $i$.

$$
e_i^{\mathrm{LOO}} = \frac{e_i}{1 - h_i} = \frac{y_i - (\alpha x_i + \beta)}{1 - \frac{1}{n} - \frac{(x_i - \bar{x})^2}{\sum_{j=1}^{n}(x_j - \bar{x})^2}}
$$

A lower RMSE indicates that the simulated camera and rendering pipeline produce pose estimates closer to those of the real hardware. This metric quantifies how reliably vision-based localization developed in simulation will transfer to the real system.

```{figure} ../_static/apriltag-fidelity-gap.png
:alt: AprilTag fidelity gap after calibration: real minus calibrated simulated distance versus ground truth for Isaac, AirSim, and Gazebo

AprilTag fidelity gap after calibration. "Isaac" in the legend refers to Pegasus Sim, which runs on NVIDIA Isaac Sim.
```

#### Minimum Rendering Specs
For the minimum rendering specs criterion, the recommended video memory (VRAM) for each simulator was taken from its official documentation. VRAM was selected as the parameter because rendering is the primary hardware bottleneck for all three platforms, and it directly determines which development machines can run the simulation. A lower VRAM requirement indicates that the simulator can run on a wider range of hardware, lowering the cost and setup burden for each developer. This metric quantifies how accessible the simulator is across the team.

#### Sensor Support
For the sensor support criterion, the number of sensors relevant to our mission that each simulator supports out of the box was counted. Sensors were only counted if they were natively supported without third-party plugins or custom integration. A higher count indicates broader built-in support and less development work to model the full vehicle. This criterion was weighted lowest because missing sensors can be added through integration, whereas fidelity limitations are inherent to the simulator's rendering engine. This metric quantifies how much of the vehicle's sensor suite the simulator can represent without additional development.

## Results
| Criterion | Weight (0-1) | Parameter | Gazebo + ArduPilot Magnitude | Gazebo + ArduPilot Score (0-10) | Gazebo + ArduPilot Value | Project AirSim Magnitude | Project AirSim Score (0-10) | Project AirSim Value | Pegasus Sim Magnitude | Pegasus Sim Score (0-10) | Pegasus Sim Value |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **Spatial Resolution Fidelity** | 0.33 | MTF50 Relative Error (%) | 127.03 | 0.00 | 0.00 | 54.29 | 7.95 | 2.65 | 35.50 | 10.00 | 3.33 |
| **Perceptual Similarity** | 0.27 | LPIPS (0-1) | 0.297384 | 0.00 | 0.00 | 0.149593 | 10.00 | 2.67 | 0.269866 | 1.86 | 0.50 |
| **AprilTag Position Error** | 0.20 | RMSE (meters) | 0.0241 | 10.00 | 2.00 | 0.0340 | 6.50 | 1.30 | 0.0524 | 0.00 | 0.00 |
| **Minimum Rendering Specs** | 0.13 | VRAM (GB) | 6 | 10.00 | 1.33 | 8 | 8.00 | 1.07 | 16 | 0.00 | 0.00 |
| **Sensor Support** | 0.07 | Count (#) | 12 | 10.00 | 0.67 | 8 | 3.33 | 0.22 | 6 | 0.00 | 0.00 |
| **Total** | | | | | **4.00** | | | **7.90** | | | **3.83** |

Project AirSim scored highest with a total of **7.90**, nearly double Gazebo + ArduPilot (**4.00**) and Pegasus Sim (**3.83**).

- **Project AirSim** was the most consistent performer. It had the best perceptual similarity (LPIPS 0.150) and ranked second on every other criterion, so it never scored 0.
- **Gazebo + ArduPilot** had the lowest AprilTag position error (0.0241 m), the lowest VRAM requirement (6 GB), and the most relevant sensors (12). However, it scored 0 on both image-fidelity criteria, which together carry 60% of the weight.
- **Pegasus Sim** had the best spatial resolution fidelity (35.50% MTF50 error) but scored poorly elsewhere, with the highest AprilTag error (0.0524 m), the highest VRAM requirement (16 GB), and the fewest relevant sensors (6).

## Conclusion
Overall, Project AirSim performed consistently well across all of the tests. One caveat is that most of the tests have inherent error, both from real-world discrepancies and because no single scene file could be shared across all of the simulators. The environments were built to be as identical as possible, but each simulator stores and generates its worlds differently, so the comparison cannot be perfect. In addition, all three finalists are capable platforms that, with enough work, could meet our mission goals. In the end, we chose Project AirSim because of its strong DMM performance, developer tools, and visual user experience.
