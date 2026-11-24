# Project 05 Submission — Simple Topic & Plan
**Student:** Toye Anike  
**Course:** AIT 790 — Robotics & Autonomous Systems  
**Deadline:** December 8  
**Chosen Topic:** Autonomous Indoor Mapping & Topological SLAM (Simulated)

---

## 1. Simple Project Topic

**Title:** *Simulated Autonomous Ground Robot for Indoor Topological Mapping with Edge-Compute Profiling*

**One-Sentence Summary:**  
Using a simulated wheeled robot (ROS2 + Gazebo), I will autonomously map an indoor floor as a semantic occupancy grid (rooms, hallways, doorways, obstacles), avoid static obstacles, return to the start, and profile latency/accuracy tradeoffs under frame-decimation constraints to simulate resource-limited embedded compute.

---

## 2. Scope Promise (De-Risked for Dec 8)

| In Scope | Out of Scope |
|---|---|
| Wheeled ground robot in simulation only | Drones or physical hardware |
| Existing SLAM library (SLAM Toolbox / RTAB-Map) | Writing SLAM from scratch |
| 2D occupancy grid + semantic post-processing (OpenCV/NumPy) | Full 3D metric reconstruction |
| Static obstacle avoidance via Nav2 or Bug planner | Dynamic obstacle avoidance |
| Frame-skipping edge optimization + latency/accuracy plot | Custom neural-network models |
| Working demo video + annotated map + 3-page technical report | Physical power measurements |

---

## 3. Milestone Plan (Week-by-Week to Dec 8)

| Week | Dates | Milestone |
|---|---|---|
| **1** | Nov 3–9 | ROS2 + Gazebo environment verified; robot drives and publishes sensor data. Fallback 2D Pygame simulator ready if ROS stack fails. |
| **2** | Nov 10–16 | SLAM Toolbox or RTAB-Map producing live occupancy grid from LiDAR/odometry. |
| **3** | Nov 17–23 | Semantic post-processing script labels rooms, hallways, doorways, obstacles on the grid. |
| **4** | Nov 24–30 | Autonomous navigation (wall-following or Nav2) + return-to-start logic implemented. |
| **5** | Dec 1–7 | Edge-profiling experiments (frame decimation), plot latency vs. accuracy, record demo video, write report. |
| **Final** | Dec 8 | Submit code repo, demo video, and technical report. |

---

## 4. Why This Project / PhD Relevance

SLAM and visual odometry are foundational to spacecraft autonomy—planetary rovers use visual odometry every drive, on-orbit servicing requires 6-DoF pose estimation, and Terrain-Relative Navigation for lunar landing is real-time mapping + localization under severe resource constraints. This project demonstrates competency in that exact algorithmic stack, plus the edge-profiling layer proves systems-level thinking relevant to orbit.
