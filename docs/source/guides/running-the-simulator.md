---
author: Tristan Ta
---

# Running the Simulator on the Lab Computer

This page describes how to start the simulator on the shared UHDT lab computer and view the simulated camera in RViz. It follows the order that was actually run: Unreal Editor, robot configs, ROS 2 bridge, clock stepper, flight controllers, MAVProxy, RViz. Anything that was not verified is marked `WIP`, `Planned`, or `Not yet tested`.

## Prerequisites

- The installation, the lab computer notes, and the rules for the shared computer in [Simulator Installation](../getting-started/simulator-installation.md), including the one-time ONNX Runtime library link.
- A separate terminal for each step. Source ROS 2 in each terminal that needs it, and never in the shared `~/.bashrc`.

## 1. Status summary

| Item | Status |
| --- | --- |
| Unreal Editor launch with the patched Blocks project | Tested |
| ROS 2 bridge publishing camera topics for two X8 planes | Tested |
| Clock stepper advancing simulation time | Tested |
| Camera view in RViz | Tested |
| Two ArduPlane SITL instances and MAVProxy launching | Tested (launch only) |
| Autonomous waypoint missions in AUTO mode | Not yet tested |
| One-command launcher script | WIP |

## 2. Starting the simulation

Start the steps in this order.

### Step 1: Unreal Editor

```bash
export LD_LIBRARY_PATH=$HOME/airsim_libs:$HOME/ProjectAirSim/unreal/Blocks/Plugins/ProjectAirSim/Binaries/Linux:$LD_LIBRARY_PATH
~/Simulator/Linux_Unreal_Engine_5.7.4/Engine/Binaries/Linux/UnrealEditor ~/ProjectAirSim/unreal/Blocks/Blocks.uproject -skipcompile
```

Wait until the Editor has finished loading. The simulation server listens on port 8989 (topics) and 8990 (services).

### Step 2: Generate the robot configs with the camera

```bash
cd ~/ProjectAirSim
source .venv/bin/activate
cd client/python/example_user_scripts/jsbsim/x8_skywalker
python gen-multi-cam.py
```

Expected output: `generated 2 planes with FFVBTCam`. This writes one robot config per plane with the camera added. See [Simulated Camera Configuration](../guides/camera-configuration.md) for what the script changes.

### Step 3: ROS 2 bridge

```bash
source /opt/ros/humble/setup.bash
source ~/ProjectAirSim/ros/install/setup.bash
ros2 run projectairsim_ros2_cpp projectairsim_ros2_cpp_node --ros-args \
    -p scene_config:=scene_x8_arduplane_multi.jsonc \
    -p sim_config_path:=$HOME/ProjectAirSim/client/python/example_user_scripts/jsbsim/x8_skywalker/sim_config
```

Giving the bridge `scene_config` makes it load the scene itself. Without it, the bridge waits for a scene that another client loaded and can hang (see Troubleshooting).

### Step 4: Clock stepper

The simulation clock is steppable: simulation time only advances when a client asks for it. Without a stepper, no new camera frames are produced. Save the following as `~/step-multi.py` and run it in a terminal with the project environment active:

```python
import time
from projectairsim import ProjectAirSimClient

c = ProjectAirSimClient()
c.connect_services()
while True:
    t = time.monotonic()
    c.request({"method": "/Sim/SceneX8ArduPlaneMulti/ContinueForSimTime",
               "params": {"delta_time": 20000000, "wait_until_complete": True},
               "version": 1.0})
    time.sleep(max(0, 0.02 - (time.monotonic() - t)))
```

```bash
cd ~/ProjectAirSim
source .venv/bin/activate
python ~/step-multi.py
```

Each request advances the simulation by 20 ms, paced to real time. The script uses only the services socket (`connect_services()`), so it does not conflict with the bridge. For the single-plane scene, the scene name in the method is `SceneX8JSBSim`.

### Step 5: ArduPlane SITL and MAVProxy (WIP)

The two flight controllers run as ArduPlane SITL instances, one per plane, and MAVProxy connects to both. The commands below come from the multi-UAV setup notes. They launched successfully, but the exact options (shown as `<run-directory>`) need to be copied from the notes into this page.

```bash
cd ~/uhdtfw_ws/src/ardupilot
# Plane 1 (instance 0): TCP 5760, UDP 9003 in, 9002 out
Tools/autotest/sim_vehicle.py -v ArduPlane -f plane --model airsim-plane -I 0 --sysid 1 \
    --no-rebuild --use-dir=<run-directory> --add-param-file=x8_arduplane_sitl.parm \
    -A --sim-address=127.0.0.1 -A --sim-port-in=9003 -A --sim-port-out=9002 --no-mavproxy

# Plane 2 (instance 1): TCP 5770, UDP 9013 in, 9012 out
Tools/autotest/sim_vehicle.py -v ArduPlane -f plane --model airsim-plane -I 1 --sysid 2 \
    --no-rebuild --use-dir=<run-directory> --add-param-file=x8_arduplane_sitl.parm \
    -A --sim-address=127.0.0.1 -A --sim-port-in=9013 -A --sim-port-out=9012 --no-mavproxy
```

Run each command in its own terminal, then start MAVProxy in a third:

```bash
mavproxy.py --master=tcp:127.0.0.1:5760 --master=tcp:127.0.0.1:5770 --console --map
```

### Step 6: RViz

```bash
source /opt/ros/humble/setup.bash
rviz2
```

Add the camera view as described in the next section.

## 3. Checking that the camera works

1. In a terminal with ROS 2 sourced, list the camera topics:

   ```bash
   ros2 topic list | grep FFVBTCam
   ```

   Expected: a `scene_camera` topic and a `camera_info` topic for each plane (`X8_0` and `X8_1`).

2. In RViz, choose **Add**, then **By topic**, and add an **Image** display (not **Camera**) for each `scene_camera` topic.
3. Tick the checkbox next to the new display. An unticked display shows "No Image".
4. Under the display's **Topic** settings, set **Reliability Policy** to **Best Effort**. The bridge publishes images with best-effort delivery, and the default reliable setting receives nothing.

## 4. Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| Editor fails with `libonnxruntime.so.1.12.1` not found | Library is not on the loader path | Create the link described in [Simulator Installation](../getting-started/simulator-installation.md) and export `LD_LIBRARY_PATH` in the launching terminal |
| Bridge exits with "Bad message" (`EBADMSG`) | A trailing comma in a robot or scene `.jsonc` file. The C++ loader accepts comments but not trailing commas; the Python loader accepts both | Remove the trailing comma in a copy of the file. Do not edit the shared stock file |
| Bridge stays on "Getting the list of available topic info" | The scene is not loaded, or another client holds the topic connection | Start the bridge with `scene_config`, and stop other clients that call `connect()` |
| RViz shows "No Image" | Display unticked, **Camera** display used, or reliability set to Reliable | Use an **Image** display, tick it, and set **Best Effort** |
| A Python script fails with `GetImages() Timeout waiting for new captured_images` | The clock is paused | Start the clock stepper |
| Stepper fails with "'delta_time' not provided" | `client.request()` modifies the dictionary it is given, so reusing one breaks the second call | Build a new request dictionary on every loop, as in the script above |
| `ros2 topic list` shows no simulator topics | ROS 2 is not sourced in this terminal, or the bridge has not found the scene | Source both setup files in every terminal and check the bridge output |
| The Editor view is first person | The camera was inserted first in the robot's sensor list | Add the camera after the existing `Chase` camera |
