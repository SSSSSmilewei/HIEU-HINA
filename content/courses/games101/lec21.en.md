> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 "Introduction to Modern Computer Graphics" course (the complete official 22-lecture series on Bilibili and the official slides); it is not an official note and strives to correspond one-to-one with the course lectures; the English version is a machine-assisted translation, and in case of discrepancy the Chinese version shall prevail. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; official videos and slides are available at the link in this entry. This page is for internal non-commercial study and exchange by teachers and students of this school only and may not be reproduced externally.

## Animation: Adding the Time Dimension to Graphics

The previous 20 lectures all rendered a “still frame”; **animation** makes the image move over time—essentially extending computer graphics from two dimensions to beyond three dimensions, and then adding a **time dimension**.

## Keyframe Animation

**Keyframe**: the practice of the traditional animation industry—the lead animator draws the key poses, and assistants create the “**in-betweens**” (in-betweening, intermediate drawings). In numerical animation, it means: given values at several times, **interpolate** the values at any intermediate time:

- Simple linear interpolation is stiff between keyframes (the velocity polyline is not smooth).
- **Cubic splines** (Catmull-Rom, etc.) give smooth transitions, using cubic polynomials piecewise and ensuring $C^1$ continuity.
- To control the timing yourself (slow in, slow out), use **Bezier-style easing** (ease-in / ease-out).

The objects of keyframe interpolation are not limited to position: rotation (note the gimbal lock problem with Euler angles; quaternion interpolation is preferable), model parameters, and camera paths all work.

## Physical Simulation: Letting the World Move by Itself

**Physical simulation** (simulation): instead of posing frame by frame, you only write down the physical laws and let the system evolve on its own—cloth, fluids, hair. Three fundamental building blocks:

**Mass-spring system** (mass-spring system): a bunch of point masses + springs connecting them. The elastic force of a spring follows Hooke's law $f_{a\to b} = k_s(|b-a| - l)\,\dfrac{b-a}{|b-a|}$ ($l$ is the rest length). The most basic cloth = a grid of point masses + structural springs (horizontal and vertical) + shear springs (diagonal) + bending springs (connecting every other point), plus large damping to resist spring oscillation. Cloth's shear resistance and bending resistance do not come naturally; they need to be assembled from these constraints.

**Particle systems** (particle systems): massive numbers of small particles (fireworks, splashes, nebulae). Each particle is subject to gravity, attraction/repulsion (simulating flocking of birds and schools of fish), collisions, etc.; particles also have a **lifecycle** (birth, aging, illness, and death). A natural fit for large-scale parallelism (GPU).

**Forward kinematics FK / inverse kinematics IK**:

- **Skeleton** (skeleton / rigging): a character is a chain of jointed bones, bound with skinning (skinning: surface points move weighted by bones).
- **Forward kinematics** (forward kinematics, FK): given each joint angle → compute where the end effector (hand) is. Simple and direct.
- **Inverse kinematics** (inverse kinematics, IK): **given where the end effector should be → solve backward for joint angles**. Numerical iterative methods: the Jacobian $J$ relates $\Delta x = J\,\Delta\theta$, iterate $\Delta\theta = J^T \Delta x$ or least squares. Problems: **non-unique solutions** (elbow can bend left or right), **no solution** (target out of reach), singular configurations (Jacobian degenerates).
- **Motion capture** (mocap): a real person wears a marker suit to record real motion and then map it to a virtual skeleton; the mainstay of the film and game industry.

## Numerical Integration: Euler's Method and Its Pathologies

Advancing a point-mass system in time requires solving the ordinary differential equations $\dfrac{dx}{dt} = v$, $\dfrac{dv}{dt} = f(x, v)$. **Explicit Euler method** (explicit / forward Euler):

$$x_{t+\Delta t} = x_t + \Delta t\, v_t, \qquad v_{t+\Delta t} = v_t + \Delta t\, a(x_t, v_t)$$

Three questions:

- **Error accumulation**: the truncation error $O(\Delta t^2)$ at each step snowballs—the entire path drifts.
- **Instability (divergence)**: in a mass-spring system, explicit Euler will **oscillate with growing amplitude** until it explodes—instability is related to step size: the smaller $\Delta t$ is, the more stable it is, but there is always an upper limit; stiff springs (large $k$) make that upper limit too small to be usable.
- Non-conservation: energy increases out of nowhere.

Improvement directions (continued in the next lecture):

- **Midpoint method**: use the derivative at the midpoint of the interval instead of the derivative at the starting point, with error $O(\Delta t^3)$;
- **Adaptive step size / implicit methods / symplectic integrators** (symplectic: preserve the energy-exchange structure, the first choice for physical simulation, such as **semi-implicit Euler**—update velocity first, then position).