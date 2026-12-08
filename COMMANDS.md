# Command Cheat Sheet — AIT790 Robotics Project
**All Verified Working Commands, Organized by Phase**

> **Critical:** Every new terminal must run `source` first (see Phase 0).
> **Critical:** `TURTLEBOT3_MODEL=burger` must be set before any TurtleBot3 command.

---

## Phase 0: Environment Setup (Run in EVERY new terminal)

```bash
source /home/toye/Projects/AIT790_Robotics_Project/setup_env.sh
```

This sets:
- ROS2 Lyrical (`/opt/ros/lyrical`)
- `TURTLEBOT3_MODEL=burger`
- Gazebo Jetty paths
networkingMode=mirrored
---

## Phase 1: Launch the Simulation (Terminal 1)

**Step 1 — Launch the Gazebo world and robot:**

```bash
source /home/toye/Projects/AIT790_Robotics_Project/setup_env.sh
ros2 launch turtlebot3_gazebo turtlebot3_world.launch.py
```

**Expected:** Gazebo Sim opens, and eventually the TurtleBot3 (Burger) appears.

> If the robot does **NOT** appear after 5 seconds, run the spawn command:
>
> ```bash
> source /home/toye/Projects/AIT790_Robotics_Project/setup_env.sh
> ros2 launch turtlebot3_gazebo spawn_turtlebot3.launch.py x_pose:=-2.0 y_pose:=-0.5
> ```

---

## Phase 2: Verify Sensors (Terminal 2)

**Check that all topics are alive:**

```bash
source /home/toye/Projects/AIT790_Robotics_Project/setup_env.sh
ros2 topic list | grep -E "scan|odom|cmd_vel|tf|map"
```

**You should see:** `/scan`, `/odom`, `/cmd_vel`, `/tf`, and eventually `/map`.

**Verify data is flowing:**

```bash
# LiDAR data (should show LaserScan message)
ros2 topic echo /scan --once

# Odometry (should show Pose + Twist)
ros2 topic echo /odom --once

# TF tree (should show odom -> base_footprint)
ros2 run tf2_ros tf2_echo odom base_footprint
```

> **Note:** If `ros2 topic hz` gives warnings on WSL2, use `ros2 topic echo --once` instead.

---

## Phase 3: Manual Teleoperation (Terminal 2 or 3)

**Launch keyboard teleop:**

```bash
source /home/toye/Projects/AIT790_Robotics_Project/setup_env.sh
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

**Controls:**
```
i = forward     k = stop      j = turn left      l = turn right
, = backward    u = fwd-left  o = fwd-right
q/z = speed up / down
```

> **Important:** The original Gazebo bridge expects `TwistStamped` on `/cmd_vel`, but
> `teleop_twist_keyboard` publishes plain `Twist`. The robot may not move with teleop.
> If teleop does not work, use the direct publish command below.

**Alternative — raw TwistStamped publish (guaranteed to move):**

```bash
source /home/toye/Projects/AIT790_Robotics_Project/setup_env.sh
ros2 topic pub /cmd_vel geometry_msgs/msg/TwistStamped "{header: {stamp: {sec: 0, nanosec: 0}, frame_id: 'base_link'}, twist: {linear: {x: 0.3}, angular: {z: 0.0}}}" --rate 10
```

Press `Ctrl-C` to stop. Change `x: 0.3` to control speed (`0.0` to stop, `0.5` to go faster).

---

## Phase 4: SLAM Toolbox — Build the Map (Terminal 3)

**Launch SLAM while the robot is driving:**

```bash
source /home/toye/Projects/AIT790_Robotics_Project/setup_env.sh
ros2 launch slam_toolbox online_sync_launch.py use_sim_time:=true
```

**Verify SLAM is publishing the map:**

```bash
ros2 topic echo /map --once | head -1
```

You should see `nav_msgs/msg/OccupancyGrid` with width and height > 0.

**Drive the robot around** (using teleop or raw publish from Phase 3). After 1–2 minutes:

---

## Phase 5: Save the Map

**After exploration is complete, save the occupancy grid:**

```bash
source /home/toye/Projects/AIT790_Robotics_Project/setup_env.sh
mkdir -p /home/toye/Projects/AIT790_Robotics_Project/maps
ros2 run nav2_map_server map_saver_cli -f /home/toye/Projects/AIT790_Robotics_Project/maps/house_map
```

This creates:
- `maps/house_map.pgm` — the grayscale occupancy grid image
- `maps/house_map.yaml` — metadata (resolution, origin)

**View the saved image:**

```bash
eog /home/toye/Projects/AIT790_Robotics_Project/maps/house_map.pgm
```

---

## Phase 6: Autonomous Frontier Exploration (Terminal 3, replaces teleop)

> **Prerequisites:** Keep Gazebo running (Terminal 1), kill teleop/SLAM if they are running.

**Step 1:** Give the robot some initial motion to warm up SLAM's transform cache.
> Option A: Teleop the robot forward 1 meter and back.
> Option B: Use the raw TwistStamped publish for 5–10 seconds.

**Step 2:** Launch SLAM Toolbox:

```bash
source /home/toye/Projects/AIT790_Robotics_Project/setup_env.sh
ros2 launch slam_toolbox online_sync_launch.py use_sim_time:=true
```

**Step 3:** In **another** terminal, launch the frontier explorer:

```bash
source /home/toye/Projects/AIT790_Robotics_Project/setup_env.sh
python3 /home/toye/Projects/AIT790_Robotics_Project/scripts/frontier_explorer.py
```

**What it does:**
- Subscribes to `/map` from SLAM Toolbox
- Detects frontiers (edges between known and unknown space)
- Drives toward the nearest frontier using `/cmd_vel` (TwistStamped)
- Uses `/scan` for reactive obstacle avoidance
- Repeats until no frontiers remain, then stops

**Monitor logs:** You should see messages like:
```
New goal: (1.23, -0.45) | 14 frontiers total
Goal reached. Picking next frontier...
No frontiers found. Exploration complete!
```

**When done, save the autonomously-generated map:**

```bash
ros2 run nav2_map_server map_saver_cli -f /home/toye/Projects/AIT790_Robotics_Project/maps/autonomous_map
```

---

## Troubleshooting Quick Reference

| Symptom | Cause | Fix |
|---|---|---|
| `Caught exception: 'TURTLEBOT3_MODEL'` | Environment variable not set | Run `source setup_env.sh` first |
| `Package 'turtlebot3_teleop' not found` | ROS2 Lyrical doesn't have it | Use `teleop_twist_keyboard` instead |
| Robot appears but doesn't move | `/cmd_vel` type mismatch | Use TwistStamped publish (Phase 3) |
| No `/odom` or `/tf` topics | Robot not spawned | Run spawn command (Phase 1) |
| SLAM drops scans / "timestamp earlier than transform cache" | SLAM started before robot moved | Move robot first, then start SLAM (Phase 6, Step 1) |
| `ros2 topic hz` shows warnings | WSL2 ROS2 daemon cache | Use `ros2 topic echo --once` instead |

---

## File Locations Reference

| File | Path |
|---|---|
| Environment setup | `/home/toye/Projects/AIT790_Robotics_Project/setup_env.sh` |
| Working maps | `/home/toye/Projects/AIT790_Robotics_Project/maps/` |
| Frontier explorer | `/home/toye/Projects/AIT790_Robotics_Project/scripts/frontier_explorer.py` |
| Launches | `/home/toye/Projects/AIT790_Robotics_Project/launch/` |
| Paper (LaTeX) | `/home/toye/Projects/AIT790_Robotics_Project/paper/main.tex` |
| Presentations | `/home/toye/Projects/AIT790_Robotics_Project/presentation/` |
