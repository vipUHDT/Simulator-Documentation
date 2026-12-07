---
author: Jia Jun Li
---

# Communication Interfaces

The UHDT Simulator contains multiple communication interfaces to connect Project AirSim, ArduPlane SITL, and external ROS 2 packages. Each interface serves their own respective purposes such as simulation mangement, flight control, sensor data, and telemetry.

The multi-UAV configuration assigns separate network endpoints to each aircraft for specific data input/outputs.

## Project AirSim Client-Server Communication

Project AirSim uses a client-server architecture to separate simulation management from simulation execution. The **client** is an application that sends requests/receives data, while the **server** processes these requests and manages the simulation. 

In Project AirSim's implementation, the python client uses the Project AirSim API to communicate with the simulation server running within Unreal Engine. The server manages the simulation environment, aircraft physics, and sensor generation. This separation allows us to develop and modify simulation workflows through python without needing to edit the underlying C++ simulation engine. Different simulation scenarios or aircraft configurations can reuse the Project AirSim server implementation without needing to repeatdly declare their own via client.

Project AirSim uses two different communication patterns, request-response and publish-subscribe. Both use Nanomsg Next Generation (NNG) mesaging over TCP but serve two different purposes.

## Nanomsg Next Generation (NNG)

Nanomsg Next Generation (NNG) is an open source messaging library designed to simplify communication between applications. It provides an API to give developers structures such as publish/subscribe, request/reply, and service discovery. This library also creates overhead over details like connection management or retries, providing more time for developers to focus on the application instead.

NNG operates over network protocols such as TCP (Transmission Control Protocol). TCP reliable and ordered connection for transferring data between applications, while NNG provides the additional functionality for organizing and exchanging messages over that connection.

NNG provides the following communication patterns being used by Project AirSim:
- **Request-Response:** A client sends a request to a server and receives corresponding response.
- **Publish-Subscribe:** A publisher distributes messages to subscribers interested in particular topics.

Project AirSim uses NNG for communication between its C++ simulation server and python client library. The python implementation uses pynng, which gives the python bindings for the NNG library.

## Request-Response Communication

Request-Response is a communication pattern where a client sends a request to a server and receives a response relaying the result of the operation requested.

Project AirSim uses this pattern for simualation management and control operations, including loading scenes, changing simulation settings, and advancing time. 

The operations require responses because next actions depend on their successful execution. For example, the python client must know that a scene has properly finished loading before accessing the aircraft, simulation settings have been applied properly before running a test, and that requested simulation advancement time has completed before proceeding with the next advancement.

This allows python client to coordinate operations with the simulation server, maintaining the correct execution sequence and identify failed requests for retries.

## Publish-Subscribe Communication

Publish-Subscribe is a communication pattern where data producers, called **publishers**, send messages to named channels called **topics**. Other applications, called **subscribers** can register their interest in specific topics and receive new messages as they are published. This means unlike request-response communication, subscribers do not need to repeatedly request each new measurement. 

Project AirSim uses this pattern to distribute simulation data, including sensor measurements and aircraft states.

A python application can subscribe to an aircraft's camera topic through `client.subscribe(topic, callback)`, so when Project AirSim generates and publishes a new camera image, the client's callback receives the image data. This is essential to the formation flight and vision based tracking project where camera images must be continously processed for apriltag detection and pose estimation. 

In our ArduPlane integration, the flight sensor measurements such as IMU, GPS, and barometer data are delivered directly to the ArduPlane SITL through ArduPlane API's UDP interface. Flight sensor measurements are also available to be published as topics for monitoring and debugging if needed for comparing ground truth.

However, unlike request-response, publish-subscribe does not guarantee that every published message is received, instead prioritizing timing of messages. Applications that require complete datasets may need additional ways to detect or handle missing measurements.

```{note}
The publish-subscribe interface is native to Project AirSim and is separate from ROS 2. The built in ROS 2 bridge application is required for translating Project AirSim topics into ROS 2 topics for future integration with formation flight and vision based tracking script and obstacle avoidance script.
```

## Network Implementation
Project AirSim uses a separate TCP ports for its two communication patterns:

| Interface | Protocol | Default Port | Purpose |
|---|---|---|---|
| Request-response services | NNG over TCP | 8990 | Simulation management, control requests, and responses |
| Publish-subscribe topics | NNG over TCP | 8989 | Streaming sensor measurements, aircraft states, and other simulation data |

## ArduPlane SITL Communication

Each ArduPlane SITL instance communicates with its corresponding ArduPlane API controller through UDP.

Two UDP connections are used for each aircraft:
- Simulated sensor measurements
- Actuator commands

Separate UDP ports are assigned to each aircraft to prevent sensor measurements and actuator commands from being transported between the wrong instances.

## MAVLink Communication

ArduPlane SITL also provides a MAVLink interface for communication with ground control applications such as MAVProxy, Mission Planner, and QGroundControl. MAVProxy is the preffered application on Linux development due to its console for commands.
```{note}
Mission Planner does not have native Linux support and will require extra setup which also causes buggy operations.
```

Each ArduPlane instance uses its own MAVLink connection, allowing ground control applications to monitor and control aircraft independently.

## Multi-UAV Network Configuration

The current two fixed wing configuration uses the following network ports:

| Interface | Direction | X8_0 | X8_1 |
|---|---|---|---|
| Sensor feedback (UDP) | Project AirSim → ArduPlane SITL | 9003 | 9013 |
| Actuator commands (UDP) | ArduPlane SITL → Project AirSim | 9002 | 9012 |
| MAVLink (TCP) | Ground Control ↔ ArduPlane SITL | 5760 | 5770 |
