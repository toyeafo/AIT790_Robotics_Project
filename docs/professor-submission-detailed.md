# Project 05 — Detailed Project Topic & Description
**Student:** Toye Anike  
**Course:** AIT 790 — Robotics & Autonomous Systems  
**Deadline:** December 8  
**Title:** *Simulated Autonomous Ground Robot for Indoor Topological Mapping with Edge-Compute Profiling*

---

## 1. Project Overview & Motivation

I choose **Project 05 (Robot Indoor Mapping / SLAM)**. The goal is to deploy a simulated wheeled ground robot that autonomously maps an indoor floor, classifies structural semantics (rooms, hallways, doorways, empty space, obstacles), avoids static obstacles, and returns to its starting pose without human intervention after a single trigger.

All development is executed in simulation (Ubuntu on WSL2, ROS2, Gazebo) because physical hardware is unavailable. This is a deliberate risk-mitigation choice: a finished simulation with real algorithmic content and performance profiling is preferable to a broken physical build.

**PhD Trajectory Relevance:**  
SLAM, visual odometry, and topological mapping are the mathematical and algorithmic foundations of spacecraft autonomy. Planetary rovers (Perseverance) use visual odometry every drive. On-orbit servicing requires 6-DoF pose estimation and collision-free path planning. Terrain-Relative Navigation (TRN) for lunar landing is, at its core, real-time mapping plus localization under severe compute constraints. This project places me in that applied-robotics vector rather than a solved consumer-automotive benchmark.

---

## 2. Hardware & Simulation Platform

| Component | Selection | Rationale |
|---|---|---|
| Robot | Wheeled ground robot (TurtleBot3 Burger) | Fails gracefully, no aerodynamic stability issues, extensive ROS2 support |
| Simulator | Gazebo (Ignition/Gazebo Classic) | Standard physics + sensor simulation, integrates natively with ROS2 |
| Compute | Host laptop via WSL2 | Development and profiling environment; simulates embedded constraints via CPU pinning and frame decimation |
| Sensors | Monocular camera + 2D LiDAR (simulated) | Sufficient for SLAM Toolbox / RTAB-Map; camera available for visual-odometry fallback |
| Obstacle Avoidance | LiDAR scan + costmap | Static obstacle avoidance via Nav2 local planner or geometric Bug algorithm |

**Fallback Simulation (Week 1):**  
If the ROS2/Gazebo stack proves too heavy to stabilize by end of Week 1, I will switch to a 2D Python/Pygame discrete-grid simulator with a ray-cast LiDAR. The same logical pipeline—sensor → feature extraction → pose update → grid map → navigation—will run unchanged.

---

## 3. Software Architecture

The stack is explicitly modular and uses existing libraries; no core SLAM algorithm is written from scratch given the ~5-week timeline.

```
┌─────────────────────────────────────────────────────────────────────┐
│                        SIMULATION LAYER                              │
│  Gazebo World  →  TurtleBot3 Burger  →  Camera + LiDAR plugins       │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      LOCALIZATION & MAPPING                          │
│  ROS2 TF + Odometry  →  SLAM Toolbox (or RTAB-Map)  →  Occupancy Grid│
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                   SEMANTIC POST-PROCESSING                           │
│  NumPy / OpenCV                                                     │
│    • Connected-component analysis on occupancy grid                 │
│    • Rooms      = large enclosed connected blobs                    │
│    • Hallways   = elongated rectangles with high aspect ratio       │
│    • Doorways   = narrow contiguous openings between room polygons  │
│    • Obstacles  = small isolated occupied blobs                     │
│    • Unknown    = unvisited free space                              │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                     NAVIGATION & CONTROL                             │
│  Nav2 (global + local planner + costmap)  OR  Bug0 / Tangent Bug   │
│    → Obstacle avoidance  →  Coverage/Exploration  →  Return-to-Start│
└─────────────────────────────────────────────────────────────────────┘
```

**Topology Output:** A "hybrid" map consisting of:
1. A metric 2D occupancy grid (from SLAM).
2. A topological/semantic overlay labeling rooms, hallways, doorways, and obstacles.

This hybrid representation mirrors early Mars rover mapping approaches and is directly relevant to resource-constrained exploration platforms.

---

## 4. Edge & Energy Constraint Layer (PhD-Relevant)

A core objective is to characterize the latency–accuracy tradeoff under constrained compute, simulating the resource budgets of embedded or spaceflight computers.

| Experiment | Description |
|---|---|
| **CPU Constraining** | Run the ROS2/Gazebo stack pinned to a single core (`taskset`) or within a CPU-limited Docker container. Log real-time factor degradation. |
| **Frame Decimation** | Instead of processing every LiDAR scan / camera frame, run the SLAM frontend every *N* frames. Propagate pose via wheel odometry (dead reckoning) in between. Vary *N* = {1, 2, 5, 10}. |
| **Metrics Logged** | End-to-end latency per frame (ms), effective FPS, map completeness (% floor area covered), map accuracy (wall locations vs. ground-truth Gazebo world), and trajectory drift (final pose error vs. ground truth). |
| **Deliverable Artifact** | A latency-vs-accuracy tradeoff plot with parameterized frame-skipping. This is a reproducible research artifact demonstrating systems-level analysis. |

If time permits, I will also document ONNX conversion of any ML-based component and report precision differences, as this is a foundational PhD skill for embedded inference.

---

## 5. Autonomy Behaviors

1. **Trigger & Go:** The robot waits at a start pose. A single trigger begins the mapping mission.
2. **Exploration:** The robot autonomously explores the environment, building the occupancy grid. Exploration terminates when coverage saturation is reached or a time budget expires.
3. **Static Obstacle Avoidance:** Obstacles (tables, chairs, trash cans represented as Gazebo models) are detected via LiDAR and avoided through local costmap inflation or geometric repulsion.
4. **Return-to-Start:** Upon exploration completion, the robot computes a path back to its recorded initial pose and executes it.
5. **Map Save & Annotation:** The occupancy grid is saved, the semantic post-processor runs, and an annotated map (rooms / hallways / doorways labeled) is produced.

---

## 6. Timeline to December 8

| Week | Focus | Success Criteria |
|---|---|---|
| **Week 1 (Nov 3–9)** | Environment setup + fail-safe fallback | ROS2 & Gazebo running; robot teleoperable; **fallback 2D simulator ready** |
| **Week 2 (Nov 10–16)** | SLAM integration | Live occupancy grid published; RViz visualization stable |
| **Week 3 (Nov 17–23)** | Semantic processing + exploration | Post-processor labels rooms/hallways/doorways; robot explores autonomously |
| **Week 4 (Nov 24–30)** | Navigation + return-to-start | Obstacle avoidance verified; robot returns to start pose reliably |
| **Week 5 (Dec 1–7)** | Profiling, demo, report | Frame-decimation experiments complete; demo video recorded; report written |
| **Dec 8** | Submission | Code repo + build instructions + video + technical report submitted |

**Risk Management Rule:** If ROS2/Gazebo is not drivable by end of Week 1, I switch to the 2D fallback immediately. A finished fallback earns more credit than a broken primary stack.

---

## 7. Deliverables

### 7.1 Code Repository
- Public Git repository with build/run instructions.
- Modular ROS2 packages (or standalone Python modules for fallback).
- Launch files or scripts to reproduce the demo.

### 7.2 Demo Video
- Screen recording of an end-to-end run: trigger → autonomous mapping → obstacle avoidance → return-to-start → annotated map output.

### 7.3 Annotated Map Output
- Raw occupancy grid (`.pgm` / `.yaml`).
- Semantically labeled overlay image (rooms, hallways, doorways, obstacles).

### 7.4 Technical Report (~4 pages max)
1. **System Architecture Diagram** — hardware + software stack.
2. **Mapping Output Visualization** — raw grid + annotated semantic overlay.
3. **Performance Table** — latency, FPS, map completeness, and drift with/without frame decimation.
4. **Spacecraft Translation** — A brief discussion of what changes for a space platform:
   - Radiation tolerance and fault-tolerant computing.
   - Absence of gravity for wheel-odometry assumptions (drone/spacecraft dynamics differ).
   - Comm-denied environments requiring full onboard autonomy.
   - Power budgets orders of magnitude tighter than a wall-powered laptop.

---

## 8. Summary

This project produces a **working, profiled, simulated autonomy stack** for indoor topological mapping. It demonstrates competence in SLAM, semantic scene understanding, autonomous navigation, and resource-constrained systems analysis—skills that transfer directly to planetary robotics, on-orbit servicing, and terrain-relative navigation research.
