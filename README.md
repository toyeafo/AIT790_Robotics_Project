# Robot Indoor Mapping (Simulated)

Autonomous ground robot maps an indoor floor (rooms, hallways, doors) using camera + odometry, avoids static obstacles, and returns to start. All work is done in simulation — no physical hardware required.

## Simulation Platform

- **ROS2 Humble + Gazebo (Ignition or Classic)**
- **Robot model:** TurtleBot3 Burger (wheeled, camera + LiDAR plugins)
- **Why TurtleBot3:** academic standard, builds out-of-the-box, extensive tutorials exist.

> **Fallback:** If ROS2/Gazebo setup proves too heavy, a 2D Python/Pygame discrete-grid simulator with ray-cast camera is used as fallback. Finish the fallback over crashing the primary stack.

## Software Pipeline

1. **Localization & Mapping**
   - SLAM Toolbox (ROS2 package) or RTAB-Map
   - Produces a 2D occupancy grid
   - Do NOT write SLAM from scratch

2. **Semantic Post-Processing**
   - Load occupancy grid in Python / NumPy / OpenCV
   - Connected-component analysis to label:
     - Rooms → large enclosed blobs
     - Hallways → thin elongated blobs (high aspect ratio)
     - Doorways → narrow gaps between room blobs
     - Obstacles → small isolated blobs

3. **Navigation & Obstacle Avoidance**
   - ROS2 Nav2 for global/local planning (if using full ROS stack)
   - OR simple Bug0 / Tangent Bug in 2D fallback simulator

4. **Return-to-Start**
   - Record initial pose; navigate back after mapping completes

## Edge / Energy Constraint (PhD-Relevant Layer)

- Constrain the simulation to 1 CPU core (`taskset` or Docker limit).
- Log Gazebo / simulator real-time factor.
- Implement frame decimation:
  - Process every Nth LiDAR scan or camera image
  - Propagate dead-reckoning via odometry in between
- Measure:
  - Map completeness (coverage % of floor area)
  - Map accuracy (wall locations vs. ground-truth grid)
  - Latency per frame with and without decimation
  - Real-time factor degradation
- Plot a latency-vs-accuracy tradeoff curve.

## Suggested Stack

| Layer | Technology |
|---|---|
| Robotics Middleware | ROS2 Humble |
| Simulator | Gazebo (Ignition or Classic) |
| Robot | TurtleBot3 packages |
| SLAM | SLAM Toolbox or RTAB-Map |
| Post-processing | Python 3, NumPy, OpenCV, Matplotlib |

## Deliverables

- [ ] RViz screenshot / final occupancy-grid visualization
- [ ] Screen recording of autonomous mapping run
- [ ] Annotated map (rooms / hallways / doors labeled)
- [ ] Brief technical report (2–3 pages):
  - System architecture diagram
  - Mapping output + semantic labels
  - CPU / latency / real-time factor results with/without frame decimation
  - Brief "spacecraft translation" paragraph: what changes for a space platform (radiation, no gravity, comm-denied)

## Fallback Checkpoints

- If ROS2 build fails by end of Week 1: switch immediately to 2D Pygame simulator. A finished fallback beats a broken primary.
- If SLAM Toolbox crashes: fall back to dead-reckoning + scan-matching (simple ICP or even feature-matching with OpenCV) to build a local map incrementally.
- Preserve a working checkpoint every weekend. Never break the working demo on a Sunday night.

## Phy-Space Angle

SLAM and visual odometry are prerequisites for planetary rovers, terrain-relative navigation (lunar/Mars landing), on-orbit servicing, and satellite formation flying. The simulation proves you understand the algorithmic stack; the edge-profiling layer proves you understand the resource constraints that matter in orbit.
