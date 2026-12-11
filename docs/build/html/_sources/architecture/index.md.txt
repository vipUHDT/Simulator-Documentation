---
author: Jia Jun Li
---

# System Architecture

The UHDT Simulator integrates Project Airsim, ArduPlane SITL, and JSBSim to provide a simulation environment for developing and testing autonomous fixed wing UAV systems. The architecture supports multiple aircrafts operating within a shared virtual environment, allowing for the development and testing of multi-UAV swarm capabilities.

## System Overview
```{figure} ../_static/Sim_Multi-UAV_Architecture.png
:width: 100%
:align: center

Multi-UAV system architecture showing the relationship between ArduPlane SITL, Project AirSim, JSBSim, and the Python client.
```

The system consists of several compenents responsible for flight control, aircraft dyanamics, and communication.

Each UAV has its own ArduPlane SITL instance, which communicates with Project AirSim through an ArduPlane API interface. JSBSim simulates the aircraft's physical behavior, while Project AirSim manages the simulation environment and generates simulated sensor measurements from JSBSim's vehicle states.

A python client initializes and manages the simulation, while MAVProxy provides the interface for monitoring and controlling the simulated fixed wing through MAVLink.

The following sections explore each subsystem in greater detail, including the respective software components, control and sensor feedback loop, multi-UAV architecture, and communication interfaces.

```{toctree}
:maxdepth: 3
:caption: Architecture

simulation-stack
control-sensor-feedback
multi-uav
communication-interface
```
