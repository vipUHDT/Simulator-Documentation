---
author: Jia Jun Li
---

# Simulation Stack

The UHDT Simulator combines multiple software frameworks to simulate a fixed wing mission. Each component is responsible for a specific function which includes, flight control, aircraft dyanmics, sensor simulation, and environment visualization.

## Software Components
```{figure} ../_static/Sim_Multi-UAV_Architecture.png
:width: 100%
:align: center
```


| Component | Description |
|---|---|
| **Project AirSim** | Core simulation framework that manages simulated vehicles, sensors, physics integration, and communication between components. |
| **Unreal Engine 5** | Provides the 3D environment, aircraft visualization, and rendering capabilities for perception sensors. |
| **JSBSim** | Flight dynamics model that calculates aircraft motion based on aerodynamic forces, moments, propulsion, and actuator inputs. |
| **ArduPlane SITL** | Runs the ArduPilot fixed-wing flight controller in software, generating control outputs from simulated sensor measurements. |
| **ArduPlane API** | Custom built integration interface connecting ArduPlane SITL to Project AirSim and its simulated aircraft. |
| **Python Client** | Connects to the Project AirSim server, loads the simulation configurations, and manages simulation execution clocks. |
| **MAVProxy** | Ground control interface similar to Mission Planner used to communicate with and control ArduPlane SITL through MAVLink. |
| **ROS 2 Bridge** | Provides an interface for connecting the simulator to ROS 2 applications and autonomy software. |

## Native and Custom Components

Project AirSim provides an excellent coverage of prebuilt simulation capabilities, which was a major factor in its selection into the candidates analyzed. These include its core simulation framework, Unreal Engine integration, JSBSim flight dynamics integration, configurable sensors, and client APIs.

The simulator subsystem has extended this framework to support ArduPlane SITL for fixed wing aircraft simulations. The existing X8 aircraft uses a basic flight control system configured within JSBSim, allowing for quick demonstration of fixed wing flight. However, this does not meet our requirements to use ArduPilot flight controller software. 

To address this limitation, we developed the custom ArduPlane API and adapted ArduPilot STIL interface to establish communication between flight controller and Project AirSim. We also configured the X8 aircraft to operate with ArduPlane SITL and integrated the required control and sensor feedback interfaces.

The implementation also includes configurations and python scripts for managing multiple aircraft within a shared environment.

## Simulation Execution
The Project AirSim server hosts the simulation environment and manages the simulated aircraft. A python client connects to the server to load the scene, aicraft configurations, initialize the aircraft, and manage simulation time.

The current implementation uses a steppable simulation clock, allowing the python client to advance simulation time. The python session must remain active throughout the whole simulation to continously advance aircraft dynamics and provide simulated sensor measurements to ArduPlane SITL.

Each aircraft is associated with an ArduPlane SITL instance that receives simulated sensor measurements and generates flight control outputs. These outputs are applied through Project AirSim directly into the JSBSim aircraft model.

During initialization, ArduPlane SITL requires continous sensor feedback before the aircraft can operate normally. Once properly initialized, ArduPlane processes the simulated sensor measurements and generates flight control outputs, which are applied to the aircraft through Project AirSim and JSBSim.

This creates a continous feedback loop between the simulated flight controller and aircraft dynamics, which is explained in the following section.