---
author: Tristan Ta
---

# Simulated Camera Configuration

This page describes the simulated nose camera that was added to the two X8 fixed-wing aircraft: what it models, how it is configured, which ROS 2 topics it publishes, and what has been measured. The camera mounting values and resolution are placeholders until the Formation Flight and Vision-Based Tracking (FFVBT) team provides the real ones.

For starting the simulator and viewing the camera, see [Running the Simulator on the Lab Computer](running-the-simulator.md).

## 1. Status summary

| Item | Status |
| --- | --- |
| Camera added to both X8 planes | Tested |
| Images published to ROS 2 and viewed in RViz | Tested |
| Field of view, resolution, and frame rate matched to the real camera | WIP (values chosen from the vendor page, not calibrated) |
| Mounting position and angle | WIP (placeholders) |
| Frame rate at the target resolution | Not yet tested |
| FFVBT script receiving the images | Planned |

## 2. Design decisions
:::{figure} ../_static/simulated-camera-pipeline.png
:alt: Simulated camera pipeline from the simulated camera in Project AirSim through the ROS 2 bridge and a ROS 2 topic to RViz
:width: 90%

Simulated camera data flow from Project AirSim to RViz.
:::

### Reference camera

The simulated camera is modeled on the Arducam IMX477 12 MP camera with an M12 3.9 mm lens. This is the camera that the Formation Flight and Vision-Based Tracking (FFVBT) subsystem plans to purchase. The values below come from the vendor product page, which lists:

- Field of view of 75° horizontal and 88° diagonal.
- Pixel size of 1.55 µm.
- Video modes of 4032 x 3040 at 20 to 30 frames per second, 3840 x 2160 at 30 frames per second, and 1920 x 1080 at 60 frames per second.

The page does not list the shutter type or numeric lens distortion values.

```{note}
Earlier design documents named a different Arducam model (AR0822). Confirm the final camera model with the FFVBT team and update this page if it differs.
```

### Choices made

- **Mode.** The 3840 x 2160 mode at 30 frames per second was chosen as the target, because the team plans to run the real camera at 4K.
- **Camera model.** The simulated camera is an ideal pinhole camera. The `fov-degrees` setting is the horizontal field of view.
- **Field of view.** 72.0° horizontal was set for the 3840 x 2160 mode. The vendor lists 75° horizontal. The 3° difference has not been resolved and should be replaced by a calibrated value.
- **Frame rate.** A capture interval of 0.0333 s gives 30 frames per second, the rate of the 4K mode.
- **Gamma.** The `target-gamma` value of 2.2 is an assumption.

### Not modeled

The simulated camera does not model lens distortion, rolling shutter, sensor noise, focus, or exposure. Algorithms tuned on the simulated images should be checked against real images before the results are trusted.

## 3. Configuration

The camera is one entry in a robot's `sensors` list. The camera uses the 4K mode of the Arducam camera (3840 x 2160). JSON must not contain trailing commas, because the ROS 2 bridge's loader rejects them.

```json
{
  "id": "FFVBTCam",
  "type": "camera",
  "enabled": true,
  "parent-link": "Frame",
  "capture-interval": 0.0333,
  "capture-settings": [
    {
      "image-type": 0,
      "width": 3840,
      "height": 2160,
      "fov-degrees": 72.0,
      "capture-enabled": true,
      "streaming-enabled": false,
      "pixels-as-float": false,
      "compress": false,
      "target-gamma": 2.2
    }
  ],
  "origin": {
    "xyz": "0.30 0.0 0.04",
    "rpy-deg": "0 0 0"
  }
}
```

| Setting | Value | Meaning |
| --- | --- | --- |
| `id` | `FFVBTCam` | Sensor name. It appears in the ROS 2 topic names |
| `parent-link` | `Frame` | The aircraft body the camera is attached to |
| `capture-interval` | 0.0333 s | Time between frames (about 30 frames per second) |
| `image-type` | 0 | Scene (color) image |
| `width`, `height` | 3840, 2160 px | The Arducam 4K mode |
| `fov-degrees` | 72.0° | Horizontal field of view |
| `streaming-enabled` | false | Do not use this camera as the Editor viewpoint |
| `target-gamma` | 2.2 | Assumed. Not measured |
| `origin.xyz` | 0.30, 0.0, 0.04 m | Placeholder mounting offset |
| `origin.rpy-deg` | 0, 0, 0° | Placeholder mounting angle |

The aircraft body frame has x forward, y to the right, and z down. The `origin` values are in meters and degrees in this frame.

The pinhole focal length in pixels follows from the width `W` and the horizontal field of view:

```text
f_px = (W / 2) / tan(fov / 2)

W = 1280 px, fov = 72°  ->  f_px = about 881 px
W = 3840 px, fov = 72°  ->  f_px = about 2643 px
```

## 4. Where the camera is added

| Setup | Files in `x8_skywalker` |
| --- | --- |
| One X8 | `sim_config/robot_x8_ffvbt.jsonc`, `sim_config/scene_x8_ffvbt.jsonc`, and the script `hello_x8_ffvbt.py` |
| Two X8 | `gen-multi-cam.py` generates `sim_config/robot_x8_multi_<i>.jsonc` for each plane |

`gen-multi-cam.py` calls the existing two-plane config generator, adds the camera block above to each generated robot file, and prints `generated 2 planes with FFVBTCam`. The generated files belong to the scene `SceneX8ArduPlaneMulti`, which has the robots `X8_0` and `X8_1`.

Two rules apply when editing these files:

- **Add the camera after the existing `Chase` camera.** The Editor view follows the first streaming-enabled camera in a robot's sensor list. Inserting the new camera first made the Editor view first person.
- **Never edit the stock robot files.** The stock robot file contains a trailing comma that the bridge rejects. The fix was made only in a copy.

## 5. ROS 2 topics

The ROS 2 bridge (`projectairsim_ros2_cpp_node`) publishes these topics:

| Topic | Type |
| --- | --- |
| `/ProjectAirsim/<SceneId>/robots/<robot>/sensors/FFVBTCam/scene_camera` | `sensor_msgs/Image` |
| `/ProjectAirsim/<SceneId>/robots/<robot>/sensors/FFVBTCam/scene_camera/camera_info` | `sensor_msgs/CameraInfo` |
| `/clock` | `rosgraph_msgs/Clock` |

Images are published with best-effort reliability. Subscribers must also request best effort. The bridge has an `image_qos_depth` parameter (default 5) for the image queue.

Because the simulation clock is steppable, frames are only produced while the clock stepper is running. See [Running the Simulator on the Lab Computer](running-the-simulator.md).
