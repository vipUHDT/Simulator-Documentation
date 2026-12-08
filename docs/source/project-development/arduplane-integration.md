---
author: Jia Jun Li
---

# ArduPlane SITL Integration Development

The main objective of this task was to integrate ArduPlane Software-in-the-Loop (SITL) with Project AirSim to support fixed wing aircraft simulations using the ArduPilot flight controller software.

From previous research, Project AirSim was listed to have built in fixed wing physics and ArduPilot integration. Instead of developing an entirely new simuation framework, the best option was to investigate the existing framework and extend its functionalities to support ArduPlane.

## Initial Project AirSim Investigation

The initial investigation focused on identifying how Project AirSim implements aircraft dynamics, fligt controllers, and communication with external autopilot software such as ArduPilot and PX4.

### Existing X8 Simulation

Project AirSim provided a Skywalker X8 fixed wing aircraft example using the JSBSim flight dynamics model.

```{note}
The Skywalker X8 JSBSim model references the research paper [*Aerodynamic Modeling of the Skywalker X8 Fixed-Wing Unmanned Aerial Vehicle*](https://doi.org/10.1109/ICUAS.2018.8453370) by Gryte et al. (2018).

The paper presents a six-degree-of-freedom aerodynamic model developed using wind tunnel experiments and numerical analysis. The JSBSim implementation also includes additional assumptions and estimated aircraft parameters, so its accuracy is not established solely by the research paper.
```

The example script provided, `hello_x8_jsbsim.py` used a python autopilot implementation `x8_autopilot.py`, to control the aircraft. This autopilot provided functions for simple control in heading, altitude, airspeed, pitch, and roll. 

A closer look into this implementation demonstrated that the X8 aircraft model and its JSBSim integration were already available. However, the python autopilot was responsible for generating flight commands rather than ArduPlane SITL.

This ultimately meant that the existing example could be reused for aircraft dynamics and simulation configurations, but a different flight controller interface was required for ArduPlane SITL.

### Existing ArduPilot Controller

Now that we have established the need for ArduPlane SITL integration. We looked at Project AirSim's ArduPilot supported quadcopter. 

The quadcopter example showed the use of an external ArduCopter SITL process to control as simulated aircraft. This brought the discovery of Project AirSim's existing `ardupilot-api` controller.

The C++ implementation in `arducopter_api.cpp` was the main file of interest as it contained the following functionality:
- UDP communication with ArduPilot SITL.
- Sending simulated sensor measurements to the flight controller.
- Receiving actuator PWM outputs from the flight controller.
- Converting PWM outputs to normalized commands for Project AirSim.

This file revealed that the existing communication framework could be reused for ArduPlane as they are fundamentally the same. However, the actuator handling was designed around multicopter outputs rather than fixed wing control surfaces and propulsion.

### ArduPilot's AirSim Backend

The ArduPilot repository also contained an existing AirSim simulator backend in `libraries/SITL/SiM_AirSim.cpp`.

This backend was responsible for receiving the simulated sensor data and transmitting actuator outputs over UDP. As expected, the output handling was distinguished between Copter and Rover configuarions, without a dedicated Plane output type.

This meant that integration will involve both the Project AirSim repository and the ArduPilot repository. 

### Required Modifications

| Component | Required Development |
|---|---|
| Project AirSim Controller | Introduce an `ArduPlaneApi` controller while reusing the existing ArduPilot communication functionality. |
| Actuator Interpretation | Convert fixed-wing PWM channels into normalized aileron, elevator, and throttle commands. |
| ArduPilot SITL Backend | Establish compatible sensor and actuator communication for ArduPlane. |
| Controller Registration | Register the new controller type so robot configuration files can select it. |
| Build System | Include the new controller implementation in the CMake and Unreal Engine build configurations. |
| X8 Configuration | Connect the ArduPlane controller to the existing JSBSim aircraft model and its sensors. |

### Project Requirements and integration

The primary requirement of the fixed wing project was to use solely ArduPilot flight controller software. This meant our simulator should have the ability to test ArduPlane flight modes, waypoint navigation, flight controller behvaior, parameters, and future autonomous operations.

The existing python based X8 autopilot could successfully demonstrate fixed wing flight, but can not become a substitute for testing these behaviors using ArduPlane firmware.

### Integration Requirements

Connection between ArduPlane SITL and existing JSBSim aircraft needed to support communication in both directions.

Simulated sensor feedback: Project AirSim needed to provide ArduPlane with simulated flight measurements, including IMU, GPS, barometer, and airspeed data. These measurements are required for the flight controller to estimate the aircraft state and calculate the appropriate control outputs. 

Flight controller outputs: The ArduPlane SITL needs to send actuator outputs to Project AirSim. Unlike a multirotor, these commands need to represent fixed wing control channels such as aileron, elevator, and throttle. The commands must be interpreted correctly before provided as inputs for the JSBSim aircraft model.

Continous simulation feedback: The system is required to repeatedly exchange sensor measurements and actuator outputs while the simulation advances. This is neccessary to maintain the closed loop system between ArduPlane and JSBSim.

Compatibility with existing Project AirSim components: The implementation is required to reuse available simulation frameworks whenever possible. This is to prevent unnecessary changes to the physics engine, sensor frameworks, and python client.
