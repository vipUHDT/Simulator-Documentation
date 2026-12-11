---
author: Jia Jun Li
---

# JSBSim FLight Dynamics and Aircraft Modeling

JSBSim is an open source flight dynamics model written in C++, simulating the physical behaviors of aircraft by calculating how aerodynamic forces, propulsion, gravity, and control inputs affect their motion. While Unreal Engine provides only the visual simulation environment, JSBSim is responsible for calculating the physical state the aircraft is in. This includes its position, velocity, orientation, and angular velocity.

JSBSim uses a nonlinear six-degree-of-freedom rigid body physics model based on Newton's laws of motion and Euler's rotational equations. 


In 2015, the NASA Engineering and Safety Center conducted a verification paper comparing JSBSim against 6 in house developed flight simulation tools. The study evaluated whether if different simulation programs produced consistent results when given the same physical models and initial conditions.

The tests included gravitational motion, aerodynamic forces, rigid-body rotation, and aircraft maneuvers. The results showed that the participating simulations generally produced a comparable result after correcting the implementation differences and accounting for the model assumptions. 

## Underlying Physics Model

The aircraft is represented as a rigid body which means its structure is assumed not be deform during the physics calculations. Its mass, center of gravity, and moments of inertia determines how it will respond to external forces and moments.

The underlying physics calculations go through these processes:
1. Calculate forces and moments: calculate aerodynamic forces, propulsion forces, gravity, and the moments acting on the aircraft using its current state and the control inputs.
2. Calculate accelerations: Apply Newton's and Euler's equations of motion to determine the translational and rotational acceleration.
3. Numerically integrate equations: Estimate how the aircraft's velocity, angular velocity, position, and orientation change over a singular simulation time step.
4. Update aircraft state: Store the results and use it as the starting state for the next physics calculation.



