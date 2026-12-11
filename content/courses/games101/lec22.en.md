> This page is an in-site lecture note compiled by the Haina Association based on Professor Lingqi Yan's official GAMES101 “Introduction to Computer Graphics” course (the complete official 22-lecture series on Bilibili and the official slides). It is not an official note and strives to correspond one-to-one with the course lectures; the English version is a machine-assisted translation, and in case of discrepancy the Chinese version shall prevail. Course © Lingqi Yan (University of California, Santa Barbara) and the GAMES course team; see the link in this entry for the official videos and slides. This page is for internal non-commercial study and exchange by teachers and students of this school only and may not be reproduced externally.

## Numerical Integration of a Single Particle: One Step Further

In the previous lecture, we saw that explicit Euler is unstable. Let us put commonly used integrators side by side:

- **Explicit Euler** (forward Euler): $\dot{}$ extrapolates using the velocity and acceleration at the **current moment**. First-order accuracy, unstable (energy keeps growing).
- **Midpoint method**: first roughly advance to a half step, then use the derivative at the midpoint to take the full step; second-order accuracy. Error drops from $O(\Delta t^2)$ to $O(\Delta t^3)$.
- **Semi-implicit (symplectic) Euler**: update velocity first, then **use the new velocity** to update position: $v_{t+\Delta t} = v_t + \Delta t\,a_t;\ x_{t+\Delta t} = x_t + \Delta t\,v_{t+\Delta t}$. First-order accuracy but **much more stable**—it is often the default configuration in game engines.
- **Implicit Euler** (implicit / backward Euler): use the derivative at the **future** moment and solve a (nonlinear) system of equations. Unconditionally stable, high cost per step, used for offline simulation.
- **Runge–Kutta** (RK4): the industry-standard fourth-order ODE solver.
- **Position-based / Verlet**: do not integrate velocity; directly **move positions** according to constraints and then back out velocities—a real-time go-to technique for cloth and rope interaction (PBD).

**Stability and error are two different things**: an integrator can be very stable but inaccurate (small energy drift yet wrong phase), or very accurate but blow up. The selling point of symplectic integrators: **long-term approximate energy conservation** (orbits neither diverge nor decay), which is why physical simulation chooses them.

## Rigid Bodies

**Rigid body**: an object that does not deform; its state is richer (position, orientation represented by a quaternion, linear velocity, angular velocity, inertia tensor), with the Newton–Euler equations $\vec{F} = m\vec{a}$ together with $\vec{\tau} = I\vec{\alpha} + \vec{\omega} \times I\vec{\omega}$ (torque, moment of inertia). Collision detection between rigid bodies (separating axis, GJK) and response (impulse) are the core of game physics engines (Havok, PhysX).

## Fluids

**Fluid simulation** has two approaches:

- **Lagrangian view** (Lagrangian): treat the fluid as a bunch of **particles** moving with the flow (each particle records its own position and velocity). **SPH** (smoothed particle hydrodynamics) is the representative: smooth kernel functions are used between particles to approximate pressure and viscosity; it was invented in astrophysics and is very popular for game splashes.
- **Eulerian view** (Eulerian): fix a grid, record the **velocity field** and density in each cell, and solve the **Navier–Stokes equations** (momentum and mass conservation for incompressible fluids):
  - Material derivative: $\dfrac{\partial \vec{u}}{\partial t} = -(\vec{u}\cdot\nabla)\vec{u} - \dfrac{1}{\rho}\nabla p + \nu\nabla^2\vec{u} + \vec{f}$;
  - The incompressibility constraint $\nabla\cdot\vec{u} = 0$ is satisfied using **pressure projection** (solving a Poisson equation, which accounts for most of the computation).
- **Hybrid methods**: **PIC / FLIP**—particles carry material information, and the grid computes derivatives (particles are transferred back and forth between the grid and particles); the workhorse for fluid in the animation industry (Houdini); **material point method** MPM is its modern evolution (snow, mud, sand).

## Course summary: one thread running through it all

At this point, the main line of GAMES101 has been covered. Looking back at this learning path: **linear algebra → transforms and projection → rasterization and z-buffer → shading and texture → geometric representation → curves and surfaces → ray tracing and acceleration structures → radiometry and the rendering equation → path tracing → materials → cameras and color → animation and simulation**. You now have the mathematical and engineering background to read modern rendering papers (SIGGRAPH) and industrial renderer code. See the course page for the final assessment; if you want to go further: real-time ray tracing (the follow-up GAMES 202 series), offline rendering (the PBRT book), and geometry processing (GAMES 102) are all natural directions.