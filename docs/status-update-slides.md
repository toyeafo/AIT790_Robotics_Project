# Status Update — Three Slide Deck
**Project:** Autonomous Indoor Mapping & Topological SLAM (Simulated)  
**Presenter:** Toye Anike  
**Date:** Week 1 Checkpoint

---

## SLIDE 1: Project Overview & Motivation

### Title
**Simulated Autonomous Ground Robot for Indoor Topological Mapping with Edge-Compute Profiling**

### What We Are Building
A wheeled ground robot that autonomously maps an indoor floor, classifies structural semantics (rooms, hallways, doorways, obstacles), avoids static obstacles, and returns to its starting pose — all in simulation.

### Why This Project (PhD Trajectory)
- **SLAM and visual odometry** are the algorithmic foundations of spacecraft autonomy.
- Planetary rovers (Perseverance) use visual odometry every drive.
- Terrain-Relative Navigation (TRN) for lunar landing = real-time mapping + localization under severe compute constraints.
- This project demonstrates competency in that exact stack, plus systems-level resource profiling.

### System Architecture
```
Gazebo Sim (TurtleBot3 House World)
        ↓
TurtleBot3 Burger: LiDAR + Camera + Odometry
        ↓
SLAM Toolbox → 2D Occupancy Grid
        ↓
OpenCV / NumPy Semantic Post-Processing
    (rooms, hallways, doorways, obstacles)
        ↓
Nav2 / Bug Planner → Return-to-Start
```

### Tech Stack
| Layer | Technology |
|---|---|
| OS | Ubuntu 26.04 LTS (WSL2) |
| Robotics Middleware | ROS2 Lyrical |
| Simulator | Gazebo Sim (Jetty) |
| Robot | TurtleBot3 Burger |
| SLAM | SLAM Toolbox |
| Post-Processing | Python, NumPy, OpenCV, Matplotlib |
| Profiling | `taskset`, frame decimation, latency logging |

---

## SLIDE 2: Current State & Week 1 Results

### Environment Setup ✅
- ROS2 Lyrical + Gazebo Jetty installed and verified on Ubuntu 26.04
- TurtleBot3 packages, SLAM Toolbox, Nav2 available via apt
- Git repository structured with workspace, launch files, and bridge configs

### Major Hurdle Overcome
**Message Type Mismatch in ROS-Gazebo Bridge**
- Default bridge config expected `geometry_msgs/msg/TwistStamped` for `/cmd_vel`
- Standard ROS teleop publishes `geometry_msgs/msg/Twist`
- **Fix:** Custom bridge config (`burger_bridge_fixed.yaml`) + unified bringup launch file
- Result: Robot now drives reliably via keyboard teleoperation

### First Deliverable
**Live SLAM map of `turtlebot3_house` world generated and saved.**
- Robot teleoperated through multiple rooms and hallways
- SLAM Toolbox produced 2D occupancy grid in real time
- Map saved as `house_map.pgm` / `house_map.yaml`
- `.pgm` shows recognizable house structure (walls, rooms, doorways)

### Sensor Verification
| Topic | Status | Rate |
|---|---|---|
| `/scan` (LiDAR) | ✅ Publishing | ~10 Hz |
| `/odom` (Wheel Odometry) | ✅ Publishing | ~30 Hz |
| `/joint_states` | ✅ Publishing | — |
| `/cmd_vel` | ✅ Subscribed by bridge | — |

### Repository Snapshot
- `setup_env.sh` — environment initialization
- `launch/robot_mapping_bringup.launch.py` — unified Gazebo + robot + bridge launch
- `params/burger_bridge_fixed.yaml` — corrected ROS↔Gazebo bridge config
- `maps/` — first occupancy grid output

---

## SLIDE 3: Roadmap to December 8

### Week 2 (Current): Autonomous Exploration
- Replace manual teleop with **autonomous frontier-based exploration**
- Options: Nav2 `ExploreLite` or custom wall-following / frontier detector
- Goal: Robot maps the house **without keyboard input**

### Week 3: Semantic Post-Processing
- Load occupancy grid in Python / OpenCV / NumPy
- **Connected-component analysis** to classify regions:
  - **Rooms** → large enclosed blobs
  - **Hallways** → elongated rectangles (high aspect ratio)
  - **Doorways** → narrow openings between room blobs
  - **Obstacles** → small isolated occupied blobs
- Output: annotated map overlay with colored labels

### Week 4: Navigation, Obstacles & Return-to-Start
- Integrate Nav2 for autonomous path planning and static obstacle avoidance
- Implement **return-to-start** behavior after coverage threshold met
- Verify in `turtlebot3_house` with placed obstacles (tables, chairs)

### Week 5: Edge Profiling, Demo & Report
- **CPU constraining:** `taskset` or Docker limit to 1 core
- **Frame decimation:** Process every *N*th LiDAR scan; dead-reckon via odometry in between
- Measure and plot **latency vs. accuracy tradeoff**
- Record demo video of end-to-end autonomous run
- Write technical report (4 pages max) with:
  - System architecture
  - Mapping output + semantic labels
  - Performance table (latency, FPS, drift)
  - **"Spacecraft Translation"** section

### Stretch Goals (If Core is Bulletproof)
- Export trajectory + camera stream for **offline Gaussian Splatting** reconstruction
- Mention NeRF / Omniverse / Isaac Sim as **future industry context** in report

### Risk Management
> "A finished fallback beats a broken primary."
- 2D Pygame simulator ready if ROS2 stack fails
- Working checkpoint preserved every weekend
- No scope creep — graphics can wait; algorithms cannot.
