---
author: Tristan Ta
---

# Simulator Installation

This page lists the programs needed to run the UHDT simulator and the order in which to install them. The simulator is made of Unreal Engine, Project AirSim (with the UHDT patches), a Python client, ROS 2 Humble with the Project AirSim bridge, and ArduPilot SITL (Software-In-The-Loop) with MAVProxy.

The steps are taken from the upstream Project AirSim, ROS 2 and ArduPilot documentation, plus what was found while setting up the shared lab computer. Each step is marked with how far it has been verified. A step marked `Not yet tested` has not been run from scratch by the author, so check it against the linked source if it fails.

```{note}
The shared lab computer already has everything on this page installed. Do not repeat these steps there. Read the Lab computer notes at the end of this page instead, then continue with [Running the Simulator on the Lab Computer](../guides/running-the-simulator.md).
```

## 1. Overview

| Order | Program | Version | Status |
| --- | --- | --- | --- |
| 1 | Ubuntu, GPU driver, and Vulkan | Ubuntu 22.04.5 | Verified on the lab computer |
| 2 | Python 3, `venv`, and Git | System Python 3.10 | Not yet tested from scratch |
| 3 | Unreal Engine (installed build) | 5.7.4 | Verified on the lab computer. Build steps Not yet tested |
| 4 | Project AirSim (UHDT patched) | v1.0.1 | Verified on the lab computer. Build steps Not yet tested |
| 5 | Project AirSim Python client | v1.0.1 | Verified on the lab computer |
| 6 | ROS 2 and the Project AirSim bridge | Humble | Verified on the lab computer |
| 7 | ArduPilot SITL and MAVProxy | Checkout in `~/uhdtfw_ws/src/ardupilot` | Verified on the lab computer. Build steps Not yet tested |

Install the programs in this order. Later steps depend on earlier ones.

## 2. Requirements

- A 64-bit Linux computer with Ubuntu 22.04. The Project AirSim Linux setup script recognizes some other Ubuntu releases, but only 22.04 was used for this project, and ROS 2 Humble is built for 22.04.
- A GPU with a driver that supports Vulkan. Unreal Engine needs one to render. Without a GPU, rendering falls back to the CPU and is very slow.
- About 200 GB of free disk space if the Unreal Engine installed build is made from source (see step 3). The finished installed build is about 40 GB.
- An Epic Games account that is linked to GitHub. It is needed to download the Unreal Engine source.
- Time. The Unreal Engine installed build takes about 4 hours or more.

## 3. Step 1: GPU driver and Vulkan

Unreal Engine on Linux needs a GPU driver that supports Vulkan, plus the Vulkan libraries.

1. Check that the NVIDIA driver works (for NVIDIA GPUs). If this prints a table with the GPU name, the driver is working:

   ```bash
   nvidia-smi
   ```

2. Install the Vulkan libraries and tools:

   ```bash
   sudo apt update
   sudo apt install libvulkan1 vulkan-tools
   ```

3. Confirm that Vulkan works. The output should list the GPU:

   ```bash
   vulkaninfo | head -n 30
   ```

If no proprietary driver is installed, or an integrated GPU is used, the Mesa Vulkan package is needed instead: `sudo apt install mesa-vulkan-drivers`. Rendering on the CPU through `llvmpipe` also works but is much slower.

Source: the Project AirSim `system_specs.md`.

## 4. Step 2: Python 3, `venv`, and Git

```bash
sudo apt install python3-dev python3-venv git
```

Ubuntu 22.04 includes Python 3.10, which is newer than the Python 3.7 minimum for the Project AirSim client. Python packages for the simulator are installed in a virtual environment (step 5), not system-wide.

## 5. Step 3: Unreal Engine 5.7 (installed build)

Project AirSim needs Unreal Engine 5.2 or 5.7. This project uses 5.7.4. The Project AirSim documentation builds the engine from source once as an *installed build*. The result is a binary copy of the engine that never recompiles, so the engine does not rebuild itself while the simulator is being developed.

`Not yet tested from scratch.` The commands below are from the Project AirSim `dev_setup_linux.md`. The lab computer already has the finished build at `~/Simulator/Linux_Unreal_Engine_5.7.4`.

1. Register with Epic and link the GitHub account so that the private Unreal Engine repository (`EpicGames/UnrealEngine`) can be accessed. Follow Epic's download instructions.
2. Clone the 5.7 branch. This is a very large download.
3. From the source folder, set up the engine and make the installed build:

   ```bash
   cd <UE source path>
   ./Setup.sh
   ./Engine/Build/BatchFiles/RunUAT.sh BuildGraph \
       -target="Make Installed Build Linux" \
       -script=Engine/Build/InstalledEngineBuild.xml \
       -set:HostPlatformOnly=true \
       -set:WithLinuxAArch64=false \
       -set:WithFullDebugInfo=false \
       -set:WithDDC=true \
       -set:GameConfigurations="DebugGame;Development;Shipping"
   ```

4. Move the result to its permanent folder, and delete the source folder if the disk space is needed:

   ```bash
   mv <UE source path>/LocalBuilds/Engine/Linux ~/UE_installed_build
   ```

5. Tell the Project AirSim scripts where the engine is. Set `UE_ROOT` in the terminal that runs the build in step 4:

   ```bash
   export UE_ROOT=$HOME/UE_installed_build
   ```

```{warning}
This build takes hours and uses most of the computer's CPU and disk. Do not run it on a shared computer. Build it on a personal machine, or copy a finished installed build to the shared computer.
```

## 6. Step 4: Project AirSim (UHDT patched)

Project AirSim v1.0.1 is used with the UHDT patches for ArduPlane and ArduPilot (written by Jia Jun Li). The patched copy is `~/ProjectAirSim` on the lab computer.

`WIP`: add the repository URL and the branch or patch files here once Jia Jun confirms where the patched copy is kept. Until then, ask him for the patched source.

`Not yet tested from scratch.` For an unpatched copy, the upstream steps are:

1. Clone Project AirSim:

   ```bash
   git clone https://github.com/iamaisim/ProjectAirSim.git
   cd ProjectAirSim
   ```

2. Install the build tools (make, cmake, ninja, and the Vulkan libraries). This script runs `apt`, so read it before running it:

   ```bash
   ./setup_linux_dev_tools.sh
   ```

3. Build the simulation libraries and the Unreal plugin and Blocks project. `UE_ROOT` must be set (step 3). The `blocks_development` target builds the plugin and the Blocks environment for the Development configuration:

   ```bash
   ./build.sh blocks_development
   ```

The first build takes a long time. Targets and options are listed in the upstream `use_source.md`.

## 7. Step 5: Project AirSim Python client

The client is installed in a virtual environment inside the Project AirSim folder.

```bash
cd ~/ProjectAirSim
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install setuptools wheel
python -m pip install -e client/python/projectairsim
```

Check the install. The command should print the path of the installed package without an error:

```bash
python -c "import projectairsim; print(projectairsim.__file__)"
```

Add `[lidar]` to the last install command (`client/python/projectairsim[lidar]`) only if LiDAR visualization is needed. It installs Open3D.

## 8. Step 6: ROS 2 Humble and the bridge

1. Enable the ROS 2 apt repository, then install the desktop package (it includes RViz) and the development tools. The repository setup commands change between ROS releases, so follow the current *Ubuntu (deb packages)* page of the ROS 2 Humble documentation for that part:

   ```bash
   sudo apt install ros-humble-desktop ros-dev-tools
   ```

   Do not run `sudo apt upgrade` on a shared computer, even though the ROS page suggests it. See the rules below.

2. Build the Project AirSim bridge package with `colcon`. This follows the upstream `ros2.md`, and it is the layout used on the lab computer:

   ```bash
   source /opt/ros/humble/setup.bash
   cd ~/ProjectAirSim/ros
   colcon build --packages-select projectairsim_ros2_cpp
   source install/setup.bash
   ```

3. Check that the bridge package is found:

   ```bash
   ros2 pkg list | grep projectairsim
   ```

Source ROS 2 in each terminal that needs it. Do not add it to a shared `~/.bashrc`.

## 9. Step 7: ArduPilot SITL and MAVProxy

Each plane runs the real ArduPilot firmware as a SITL program on the computer. MAVProxy is the console used to talk to the planes.

`Not yet tested from scratch.` The steps follow the upstream Project AirSim `ardupilot.md`.

1. Clone ArduPilot with its submodules and run its prerequisite script:

   ```bash
   mkdir -p ~/uhdtfw_ws/src
   cd ~/uhdtfw_ws/src
   git clone --recursive https://github.com/ArduPilot/ardupilot.git
   cd ardupilot
   Tools/environment_install/install-prereqs-ubuntu.sh -y
   ```

   This script installs system packages with `apt`. Read it before running it on a shared computer.

2. Apply the UHDT ArduPilot patch that adds the `airsim-plane` model. `WIP`: add the patch location or branch here once Jia Jun confirms it.
3. Build the ArduPlane SITL program. The first run of `sim_vehicle.py` without `--no-rebuild` also builds it. The startup commands are in [Running the Simulator on the Lab Computer](../guides/running-the-simulator.md).
4. Check that MAVProxy is installed:

   ```bash
   which mavproxy.py
   ```

   If this prints nothing, open a new terminal or add `~/.local/bin` to `PATH`.

## 10. Checking the whole installation

Run these checks before moving on. Each one tests one step.

| Check | Command | Expected result |
| --- | --- | --- |
| GPU and Vulkan | `vulkaninfo \| head -n 30` | Lists the GPU |
| Python client | `python -c "import projectairsim"` | No error (virtual environment active) |
| ROS 2 | `ros2 pkg list \| grep projectairsim` | Shows the bridge package |
| MAVProxy | `which mavproxy.py` | Prints a path |
| Unreal Editor | See [Running the Simulator on the Lab Computer](../guides/running-the-simulator.md), Step 1 | The Editor opens the Blocks project |

## Lab computer notes

This section applies only to the shared UHDT lab computer.

### What is installed

| Component | Version or location |
| --- | --- |
| Operating system | Ubuntu 22.04.5 |
| Project AirSim | v1.0.1 in `~/ProjectAirSim`, with the ArduPilot and ArduPlane integration patches applied |
| Unreal Editor | 5.7.4 in `~/Simulator/Linux_Unreal_Engine_5.7.4` |
| Unreal project | `~/ProjectAirSim/unreal/Blocks/Blocks.uproject` (the patched Blocks project, not the stock one) |
| ROS 2 | Humble, with the bridge workspace in `~/ProjectAirSim/ros/install` |
| ArduPilot | `~/uhdtfw_ws/src/ardupilot` (contains `Tools/autotest/sim_vehicle.py` and `build/sitl/bin/arduplane`) |
| Python environment | `~/ProjectAirSim/.venv` |
| Scene and robot configs | `~/ProjectAirSim/client/python/example_user_scripts/jsbsim/x8_skywalker/sim_config` |

### Rules for the shared computer

The lab computer is used by other teams, including GPU work such as YOLO model training. Setup steps must not disturb their work.

- Do not run `apt autoremove`, `apt purge`, or `apt upgrade`. They change system packages, including GPU drivers and libraries, that other users' work depends on. The simulator setup installs everything in the home directory and does not need them.
- Do not build the Unreal Engine on this machine.
- Do not edit or delete other users' files.
- Do not rebuild or overwrite the shared Project AirSim workspace without telling its owner.
- Source ROS 2 per terminal. Do not add it to the shared `~/.bashrc`.
- Stop only processes that you started.

### One-time setup: the ONNX Runtime library

The Editor fails to load the Project AirSim plugin with an error that `libonnxruntime.so.1.12.1` cannot be found. The plugin ships the library as `libonnxruntime.so`, but its internal name (soname) is `libonnxruntime.so.1.12.1`. A symbolic link under the expected name fixes this without changing any shared files.

1. Create the link:

   ```bash
   mkdir -p ~/airsim_libs
   ln -s ~/ProjectAirSim/unreal/Blocks/Plugins/ProjectAirSim/Binaries/Linux/libonnxruntime.so ~/airsim_libs/libonnxruntime.so.1.12.1
   ```

2. Confirm the soname (the output should contain `libonnxruntime.so.1.12.1`):

   ```bash
   readelf -d ~/ProjectAirSim/unreal/Blocks/Plugins/ProjectAirSim/Binaries/Linux/libonnxruntime.so | grep -i soname
   ```

The `LD_LIBRARY_PATH` setting is needed in every terminal that launches the Editor. It is part of the launch command in [Running the Simulator on the Lab Computer](../guides/running-the-simulator.md).

## Troubleshooting

| Symptom | Cause | Fix |
| --- | --- | --- |
| Editor fails with `libonnxruntime.so.1.12.1` not found | Library is not on the loader path | Create the link in the lab computer notes and export `LD_LIBRARY_PATH` in the launching terminal |
| `vulkaninfo` fails or shows only `llvmpipe` | No Vulkan-capable GPU driver | Check `nvidia-smi`, install the Vulkan packages (step 1), or expect very slow CPU rendering |
| `import projectairsim` fails | Virtual environment not active, or the client was not installed | Run `source ~/ProjectAirSim/.venv/bin/activate` and repeat step 5 |
| `ros2 pkg list` does not show the bridge | ROS 2 or the workspace was not sourced | Source both setup files, or repeat the `colcon build` in step 6 |
