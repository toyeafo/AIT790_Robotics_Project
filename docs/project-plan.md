# Project 05: Robot Indoor Mapping (Simulated)

Chosen: Option B | Due: December 8

## Project Overview

Autonomous ground robot maps an indoor floor (rooms, hallways, doors) using camera + odometry, avoids static obstacles, and returns to start. All work is done in simulation — no physical hardware required.

---

## 1. Objectives

| ID | Objective | Priority |
|---|---|---|
| O1 | Install and configure ROS2 Humble + Gazebo + TurtleBot3 | High |
| O2 | Generate a 2D occupancy grid via SLAM Toolbox or RTAB-Map | High |
| O3 | Label semantic regions (rooms, hallways, doorways, obstacles) from the grid | High |
| O4 | Navigate autonomously while avoiding static obstacles | High |
| O5 | Return to initial pose after mapping completes | High |
| O6 | Profile latency and accuracy under single-core and frame-decimation constraints | Medium |
| O7 | Produce demo video, annotated map, and brief technical report | Medium |

---

## 2. System Architecture

```
+----------+     +--------------------+     +------------------+
|  Gazebo  | --> |  TurtleBot3 Burger | --> |  LiDAR + Camera  |
+----------+     +--------------------+     +------------------+
                                                      |
                                                      v
+----------+     +--------------------+     +------------------+
|  Map     | <-- |  SLAM Toolbox      | <-- |  Odometry + Scan |
+----------+     +--------------------+     +------------------+
       |
       v
+------------------------+     +------------------+
| Semantic Post-Processing | --> |  Annotated Map   |
| (NumPy / OpenCV)         |     +------------------+
+------------------------+
       |
       v
+------------------------+     +------------------+
|  Nav2 / Bug Planner    | --> |  Return-to-Start |
+------------------------+     +------------------+
```

---

## 3. Simulation Platform

| Component | Specification | Purpose |
|---|---|---|
| Robotics Middleware | ROS2 Humble | Node management, topics, TF |
| Simulator | Gazebo (Ignition or Classic) | Physics + sensor simulation |
| Robot Model | TurtleBot3 Burger | Wheeled robot with camera + LiDAR plugins |
| SLAM | SLAM Toolbox or RTAB-Map | 2D occupancy-grid mapping |
| Navigation | Nav2 (full stack) | Global/local path planning and obstacle avoidance |

### 3.1 Fallback Setup (No ROS/Gazebo Required)

If the primary stack proves too heavy to set up in time:

| Component | Fallback Alternative |
|---|---|
| Simulator | 2D Python/Pygame discrete-grid simulator with ray-cast camera |
| SLAM | Dead-reckoning + scan-matching (simple ICP or OpenCV feature-matching) |
| Navigation | Bug0 / Tangent Bug algorithm in Python |

**Approach:**
1. Build a 2D grid world in Pygame.
2. Drive a simulated robot with odometry and ray-cast LiDAR.
3. Incrementally build an occupancy grid, then apply the same semantic post-processing and navigation logic.
4. Profile frame latency with/without decimation by skipping every Nth scan.

---

## 4. Software Stack

| Layer | Technology |
|---|---|
| OS | Ubuntu 22.04 (ROS2 Humble) |
| Language | Python 3 |
| Robotics | ROS2 Humble, TurtleBot3 packages, SLAM Toolbox, Nav2 |
| Simulation | Gazebo |
| Post-processing | NumPy, OpenCV, Matplotlib |
| Profiling | `taskset`, ROS2 logging, custom frame timers |

---

## 5. Mapping Pipeline

### 5.1 Sensor Capture
- LiDAR scan at 10 Hz (or decimated every Nth frame)
- Camera image at 10 Hz (optional for visual odometry fallback)
- Odometry propagated between decimated frames

### 5.2 SLAM
- Feed scans + odometry into SLAM Toolbox (or RTAB-Map)
- Generate 2D occupancy grid in real time
- Do NOT write SLAM from scratch

### 5.3 Semantic Post-Processing
1. Load occupancy grid in Python / NumPy / OpenCV.
2. Connected-component analysis to label:
   - **Rooms** → large enclosed blobs
   - **Hallways** → thin elongated blobs (high aspect ratio)
   - **Doorways** → narrow gaps between room blobs
   - **Obstacles** → small isolated blobs
3. Optionally dilate/erode to clean noise.
4. Export annotated visualization.

### 5.4 Navigation & Return-to-Start
- Use Nav2 `NavigateToPose` action to drive to unexplored frontiers.
- After coverage threshold is reached, send robot back to recorded initial pose.
- In fallback: implement Bug0 / Tangent Bug and store start coordinates.

---

## 6. State Machine

```
States: INITIALIZE → MAPPING → EXPLORING → RETURNING → COMPLETE

Transitions:
  INITIALIZE  -> MAPPING     (robot spawned, sensors active)
  MAPPING     -> EXPLORING   (first occupancy grid received)
  EXPLORING   -> RETURNING   (coverage threshold met or no frontiers)
  RETURNING   -> COMPLETE    (pose within tolerance of start)
```

On `RETURNING`:
- Navigate to recorded `(x, y, yaw)` using global planner.
- Abort with local obstacle avoidance if new obstacles detected.

---

## 7. Edge / Energy Constraint Layer

| Strategy | Implementation | Expected Impact |
|---|---|---|
| **Single-core limit** | `taskset` or Docker `--cpus=1` | Models constrained compute |
| **Frame decimation** | Process every Nth LiDAR scan; dead-reckon in between | Lower CPU load, some drift |
| **Real-time logging** | Log Gazebo real-time factor each second | Quantifies sim slowdown |
| **Latency profiling** | Timestamps around callback entry/exit | Per-frame cost |

### Metrics to Collect
- Map completeness (% of floor area covered vs. ground-truth)
- Map accuracy (wall locations vs. ground-truth grid)
- Latency per frame (with / without decimation)
- Real-time factor degradation under 1-core constraint
- Latency-vs-accuracy tradeoff curve

---

## 8. Implementation Phases

### Phase 1: Bringup (Week 1)
- [ ] Install ROS2 Humble + Gazebo + TurtleBot3 packages.
- [ ] Launch TurtleBot3 in a simple Gazebo world.
- [ ] Drive manually with teleop; verify topics.
- [ ] **Checkpoint:** working teleop in simulation.

### Phase 2: Single-Room SLAM (Week 2)
- [ ] Launch SLAM Toolbox with TurtleBot3.
- [ ] Map a single-room Gazebo world.
- [ ] Save and inspect first occupancy grid.
- [ ] **Checkpoint:** saved `.pgm` + `.yaml` map.

### Phase 3: Multi-Room Navigation (Week 3)
- [ ] Expand to multi-room world.
- [ ] Integrate Nav2 for autonomous obstacle avoidance.
- [ ] Verify return-to-start behavior.
- [ ] **Checkpoint:** autonomous run from start → explore → return.

### Phase 4: Semantic + Profiling (Week 4)
- [ ] Implement semantic post-processing (rooms, hallways, doors).
- [ ] Implement frame-skip profiler; collect tradeoff data.
- [ ] Run 1-core constrained trials and generate plots.
- [ ] **Checkpoint:** annotated map + latency-vs-accuracy plot.

### Phase 5: Demo & Report (Week 5)
- [ ] Record demo video (screen capture of autonomous mapping run).
- [ ] Write brief technical report (2–3 pages).
- [ ] Submit deliverables.
- [ ] **Checkpoint:** final repo with README, code, video, report.

---

## 9. Testing Plan

| Test | Method | Pass Criteria |
|---|---|---|
| SLAM quality | Compare saved map to Gazebo world floor plan | Walls align within 1 grid cell |
| Semantic labels | Visual inspection of annotated map | Rooms, hallways, doors clearly separated |
| Obstacle avoidance | Place static obstacles in Gazebo; run Nav2 | No collisions during mapping |
| Return-to-start | Record start pose; measure final pose | Within 0.5 m / 10° of origin |
| Real-time factor | Log Gazebo RTF during run | > 0.7 on 1 core; > 0.9 on unconstrained |
| Test | Method | Pass Criteria |
|---|---|---|
| Latency tradeoff | Measure per-frame latency at N = 1, 2, 5, 10 | Plot shows monotonic latency reduction |

---

## 10. Risks & Mitigations

| Risk | Impact | Mitigation |
|---|---|---|
| ROS2/Gazebo install issues | Week 1 delay | Use pre-built Docker image; fallback to Pygame |
| SLAM Toolbox crashes | No map output | Fallback to ICP scan-matching + OpenCV |
| Low RTF on single core | Sim too slow to test | Reduce sensor rates; shrink world size |
| Nav2 configuration complexity | Week 3 delay | Use TurtleBot3 Nav2 bringup launch files |
| Multi-room Gazebo world build | Time sink | Reuse existing world files from ROS tutorials |

---

## 11. Deliverables

1. Source code repository with ROS2/Python modules, launch files, and post-processing scripts.
2. `README.md` with setup instructions and stack overview.
3. RViz screenshot / final occupancy-grid visualization.
4. Screen recording of autonomous mapping run.
5. Annotated map (`annotated_map.png`) with rooms, hallways, and doors labeled.
6. Brief technical report (`report.pdf` or `report.md`, 2–3 pages):
   - System architecture diagram
   - Mapping output + semantic labels
   - CPU / latency / real-time factor results with/without frame decimation
   - Brief "spacecraft translation" paragraph (radiation, no gravity, comm-denied)

---

## 12. Future Enhancements

- Dynamic obstacle avoidance (moving actors in Gazebo).
- 3D voxel mapping with RTAB-Map for multi-floor environments.
- Sensor fusion with IMU for improved odometry.
- Deployment to physical TurtleBot3 for real-world validation.
- Integration with topological graph representations for higher-level planning.

---

## 13. Spacecraft Angle

SLAM and visual odometry are prerequisites for planetary rovers, terrain-relative navigation (lunar/Mars landing), on-orbit servicing, and satellite formation flying. The simulation proves understanding of the algorithmic stack; the edge-profiling layer proves understanding of the resource constraints that matter in orbit.

---

## 14. Fallback Checkpoints (Preserve Working State)

- If ROS2 build fails by end of Week 1: switch immediately to 2D Pygame simulator. A finished fallback beats a broken primary.
- If SLAM Toolbox crashes: fall back to dead-reckoning + scan-matching (simple ICP or even feature-matching with OpenCV) to build a local map incrementally.
- Preserve a working checkpoint every weekend. Never break the working demo on a Sunday night.
