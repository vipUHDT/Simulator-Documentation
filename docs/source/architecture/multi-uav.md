---
author: Jia Jun Li
---

# Multi-UAV Architecture

The UHDT Simulator supports multiple fixed wing aircraft operating within a shared Project AirSim environment. Each aircraft has an independent flight controller, JSBSim model, and sensor feedback system, which allows for multiple UAVs to simulated concurrently.

The current architecture uses two X8 aircraft to establish the foundation for future autonomous swarm capabilities, including leader follower coordination and formation flight.

```{figure} ../_static/Sim_Multi-UAV_Architecture.png
:width: 100%
:align: center
```

## Independent UAV Instances

Each simulated UAV operates using a separate ArduPlane SITL instance, allowing individual aircraft to maintain their own flight controller state, flight modes, and control outputs.

Within Project AirSim, both aircraft use the same C++ ArduPlaneAPi class, but a separate instance is created for each aircraft. Each instance communicates with its corresponding ArduPlane SITL process and manages its own control outputs and sensor feedback. Similarily, each aircraft has its own JSBSim flight dynamics model to independtly simulate its physical behavior.

Each ArduPlane SITL instance is manually assigned a unique MAVLink system ID (SYSID) and network endpoints when starting the SITL. This allows MAVProxy to communicate with the aircraft individually while preventing their control and sensor data from being mixed. 

## Scene and Vehicle Configuration

Project AirSim uses scene (jsonc) and robot (xml) configuration files to define the simulated environment and aircraft.

The `scene_x8_arduplane_multi.jsonc` file defines the shared simulation scene and contains two aircraft actors, `X8_0 and X8_1`. Each actor references its own robot connfiguration file.


| Configuration File | Purpose |
|---|---|
| `scene_x8_arduplane_multi.jsonc` | Defines the shared simulation environment, aircraft instances, initial positions, and simulation clock. |
| `robot_x8_multi_0.jsonc` | Configures the first X8 aircraft, including its controller, physics model, sensors, and communication settings. |
| `robot_x8_multi_1.jsonc` | Configures the second X8 aircraft using the same baseline configuration but with separate communication settings. |

Both robot configuration files currently use the same X8 aircraft model and sensor configuration, but have separate network endpoints to communicate with their own respective ArduPlane SITL instances.

Keeping these configurations separate also allows each aircraft to be customized independtly. In the future the leader and follower aircraft will use different sensor payloads and JSBSim models based on differing weight and size.

## Simulation Management

The multi-UAV simulation uses a single Python client session to manage both aircraft within the same Project AirSim environment.

The python client loads the scene and creates separate Drone objects for `X8_0` and `X8_1`. It advances the shared simulation clock using `world.continue_for_sim_time()`, allowing both aircraft to progress within the same simulation timeline. 

Currently, the client advancement interval is 20 ms, which means each request advances the simulation by 20 ms. With the simulation time step of 4 ms, this corresponds to 5 simulation steps per request. This means the aircraft state changes 5 times per client request.

Project AirSim's shared world approach with the client and server architecture allows both aircraft to advance with synchronized simuation time without requiring separate python clients, while their ArduPlane SIL instances remain responsible for independent flight control. This also eliminiates the need for managing the synchronization between mutliple python client sessions.

## Future Swarm integration

The multi-UAV architecture provides the foundation crucial for developing the autonomous coordination algorithms of formation flight. 

The formation flight and vision based tracking scripts will be integrated in the following Spring 2027 semester. A following page will be created explaining its integration.

