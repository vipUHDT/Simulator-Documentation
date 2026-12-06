---
author: Connor Nishimoto
---

# Environment Design
## Abstract
The simulation environment is designed to take real-world data from official sources such as USGS, NOAA, and Hawaii Statewide GIS, and create a replicated model in the simulation. This will allow our simulated missions to more closely mimic real life, while also allowing for better planning and iteration.

## Overview
Currently, the simulation is built on Project AirSim, so the scripts are set up so that you can automatically import the built environments into Unreal Engine using a build script. The environment is not constrained to Unreal Engine, though, as future compatibility with Isaac Sim, Unity, or other simulation platforms can be retrofitted where deemed necessary. As of **December 5, 2026**, the simulation environment is able to fully render, and the test site of Kawainui Airfield has been recreated.

## Development
### Fall 2026
When creating the simulation environment, different options were considered. It was clear that manually building the entire environment from scratch was not realistic, so externally created models were evaluated. The first options considered were Cesium for Unreal Engine and Blosm for Blender. These tools use real-world map data, such as Google 3D tiles, to create 3D models of the simulated environment. Fundamentally, these tools would work for our environment, and future testing may be conducted to compare the different options. However, we have not chosen them for now, for a couple of reasons.

For Cesium, an API key is needed to stream the data, and there is a limit to the amount of free usage available. Ideally, we would like our simulation environment to run completely on our own computers without the need for an API key.

Blosm is a Blender add-on that imports real-world data, such as OpenStreetMap buildings and terrain, and can also import Google 3D tiles. Importing the Google 3D tiles requires an API key, but once imported, the environment can be saved and used offline. This option is a bit more promising, and tests of its rendering will be compared for our final product.

For our current implementation, a Python client was used to create an environment builder. The builder is a Python command-line tool that converts public geospatial data into Unreal Engine assets.

```{figure} ../_static/environment-builder-ffbd.png
:alt: Functional flow block diagram of the environment builder. 1.0 Load configuration leads to 2.0 Process terrain, which branches in parallel into 3.0 Model surface, 4.0 Process imagery, and 5.0 Build surrounding terrain. These rejoin and flow sequentially through 6.0 Extract buildings, 7.0 Locate trees, and 8.0 Georeference scene, ending at the manual reference step 9.0 Import into Unreal Engine.
:width: 100%

Functional flow block diagram (FFBD) of the environment builder. The libraries used in each function are listed beneath its block.
```

Driven by a configuration file, the builder processes two nested areas: a detailed 5 × 5 km core centered on the Kawainui model airplane field, and a coarser 20 × 20 km surrounding region.

The workflow begins by processing elevation data into a bare-earth terrain model and a 16-bit heightmap. It then compares a lidar-derived surface model against that terrain to find the height of above-ground objects. In parallel branches, the tool converts aerial imagery into a ground texture and a vegetation index (NDVI), while height-matching 10 m elevation data to the core to form the surrounding terrain.

From these layers, the client generates 3D scene features and spatial metadata. It combines building footprints with the lidar heights to extrude flat-roof 3D meshes, and it estimates tree positions and heights from vegetated areas that stand above the ground. To align GPS and altitude in the simulator, it also records the scene's geographic origin and geoid height.

Finally, the tool outputs the heightmaps, texture, building meshes, tree points, and a manifest of scale and placement values, which are then imported into Unreal manually.
