---
author: Jia Jun Li
---

# Control and Sensor Feedback Loop

The simulator uses a closed loop system that connects ArduPlane SITL with Project AirSim and JSBSim. ArduPlane SITL generates flight control commands based on simulated sensor measurements, while JSBSim calculates the aircraft's response to these commands. Project AirSim then generates the updated sensor measurements and returns them back to the flight controller.
```{figure} ../_static/Sim_FFBD.png
:width: 100%
:align: center
:name: fig-control-feedback

Control and sensor feedback loop between ArduPlane SITL, Project AirSim, and JSBSim.
```

## Flight Control and Actuator Commands

ArduPlane SITL acts as the simulated flight controller, processing sensor measurements and generating PWM outputs for the fixed wing's control surfaces and motor. 

The custom ArduPlane API receives the PWM outputs and normalizes it for the Project AirSim actuator interface. Normalization converts the PWM values into standardized control commands. The current implementation uses normalized values ranging from -1 to +1 for elevons, and 0 to 1 for throttle. This allows the simulation framework to interpret the acuator commands separate from the original PWM units. The conversion is implemented in `servo_mapping.hpp` which provides the `NormalizeSurface()` function converts PWM values to a range -1 to +1 , where 0 represents the neutral position. The `NormalizeThrottle()` function converting PWM values to a range of 0 to 1. Both functions also constrain the PWM values to their defined limits.

## Aircraft Dynamics

The Project AirSim actuator interface translates the normalized commands into inputs for the JSBSim aircraft control surface and propulsion system. 

```{note}
JSBSim is an open source flight dynamics model that simulates the physical behavior of the aircraft. It uses a six-degree-of-freedom (6-DOF) model, this accounts for three dimensional translational and rotational motion. Aircraft properties such as mass, inertia, aerodynamics, propulsion, and flight control systems are defined through the xml configuration files.
```

JSBSim then calculates the aircraft's response to these inputs based on its characteristics. The resulting forces and moments are used to update the aircraft state, including position, orientation, velocity, and angular rotation.

## Simulated Flight Sensor Feedback

Project AirSim uses the updated aircraft state to generate simulated flight sensor measurements such as IMU, GPS, compass, barometer, and airspeed data.

These measurements are returned through the ArduPlane API into ArduPlane SITL, where they are processed to determine the next flight control outputs. 

The feedback process repeats as simulation time advances. The current configuration uses a fixed 4 ms time step, corresponding to a nominal simulation update rate of 250 Hz. This rate defines simulation progression rather than the actual flight controller or sensor update rates. Sensors requiring updates above 250 Hz may need additional considerations, such as smaller simulation steps or interpolation.