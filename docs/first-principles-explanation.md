# Project 05 Explained from First Principles
**How a Simulated Robot Learns to See, Map, and Navigate an Indoor World**

---

## 1. The Core Problem: Mapping the Unknown

Imagine you are blindfolded, dropped in the center of a house you have never visited, and told:

> *"Draw a complete floor plan. Label every room, hallway, and doorway. Mark where the chairs and tables are. Then walk back to where you started — without taking the blindfold off."*

That is precisely the problem this robot is solving. The catch: the robot has never seen the house before. It must build the map *while* it is moving through it, using only the sensors on its body.

---

## 2. What Is SLAM? (The Compass-and-Pedometer Analogy)

**SLAM** stands for **Simultaneous Localization and Mapping**.

Break it down:

- **Localization** = figuring out *where you are*
- **Mapping** = drawing *what the world looks like*
- **Simultaneous** = doing both *at the same time*

### The Analogy: Drawing a Map While Walking Through a Dark Museum

Imagine walking through a pitch-black museum with three tools:

1. **A pedometer** that counts your steps.
2. **A laser pointer** that tells you the distance to the nearest wall.
3. **A notepad** where you sketch what you see.

You take a step forward. The pedometer says, *"You are now 1 meter north of where you started."* You shine your laser around. It bounces back from walls at 2 meters to your left, 3 meters ahead, and 1 meter to your right. You sketch a corridor on your notepad.

But your pedometer is cheap. It drifts. After 100 steps, it thinks you are 5 meters to the right of where you actually are. If you keep trusting it blindly, your sketch becomes a squiggly mess.

So you look for a *landmark* — a doorway you recognize. *"Ah, I have seen this doorway before. If I am at the doorway, then all those pedometer readings from the last 30 steps must be slightly wrong."* You correct your position, and your sketch snaps back into alignment.

That is SLAM.
- The **pedometer** = **wheel odometry** (counting how far the robot's wheels have turned).
- The **laser pointer** = **LiDAR** (a spinning laser that measures distances to walls 360° around the robot).
- The **notepad** = the **occupancy grid** (the map the robot is building).
- The **landmark loop-closure** = how SLAM corrects drift when it revisits a place.

---

## 3. The Occupancy Grid: A Giant Game of Minesweeper

Once the robot has laser measurements and a sense of where it is, it needs a way to *store* what it has learned. It uses an **occupancy grid**.

Think of the floor as a giant sheet of graph paper. Each cell is a tiny square, maybe 5 cm × 5 cm. Every cell stores a number:

- **0** = definitely empty (I have looked here; nothing is here).
- **1** = definitely occupied (a wall, a chair, a table leg).
- **0.5** = unknown (I have never looked here).

### The Analogy: Minesweeper

If you ever played Minesweeper, you know the grid starts gray. As you click cells, numbers appear. Some cells become safe (white), some become mines (red flags). The occupancy grid works the same way:

- **Gray cells** = unknown space.
- **White cells** = free space the robot has driven through.
- **Black cells** = obstacles detected by LiDAR.

Every time the robot takes a LiDAR scan, hundreds of laser beams hit walls and bounce back. The robot says:

> *"I know there is a wall at this coordinate. Mark that cell black. And I know the space between me and that wall is empty. Mark all those cells white."*

After a few minutes of driving, the grid becomes a recognizable floor plan.

---

## 4. Semantic Post-Processing: Coloring the Blueprint

The raw occupancy grid is just black and white pixels. It does not *know* that a big blob is a "living room" and a thin corridor is a "hallway." That is where **semantic post-processing** comes in.

### The Analogy: An Architect Color-Coding a Floor Plan

An architect receives a black-and-white blueprint. She takes crayons and colors different regions:

- **Blue** for bedrooms (big, enclosed rectangles).
- **Yellow** for hallways (long, thin strips connecting rooms).
- **Red** for doorways (narrow gaps between two big colored regions).
- **Brown** for obstacles like furniture (small isolated blobs inside a room).

Our robot does the same thing — but with math instead of crayons. It uses **connected-component analysis** (a computer-vision algorithm) to find blobs of connected white or black pixels. Then it classifies each blob based on its geometry:

| Shape | Classification | Why |
|---|---|---|
| Large, enclosed blob | **Room** | Big area with walls on all sides |
| Long, thin rectangle | **Hallway** | High length-to-width ratio |
| Narrow gap between two big blobs | **Doorway** | Acts as a bridge between rooms |
| Small isolated blob | **Obstacle** | A chair, table, or trash can |

The result is a **hybrid map**: a metric grid (where everything is in meters) + a semantic overlay (where everything has a meaning).

---

## 5. Autonomous Exploration: The Candle-in-the-Dark Analogy

So far, the robot is a tourist with a guide (you pressing keyboard keys). For the final project, it must explore **on its own**.

### The Analogy: Exploring a Dark House with a Candle

Imagine you are in a dark house holding a candle. You can only see a few feet in front of you. How do you explore the entire house without a map?

**The simplest strategy: wall-following.**

> Keep your left hand on the wall and walk forward. If you hit a corner, turn left. Keep going. Eventually, you will trace the perimeter of every room.

This is called the **Bug0 algorithm** in robotics. It is not optimal, but it is guaranteed to explore everything connected to a wall.

**A smarter strategy: frontier exploration.**

> Look at your map. Find the boundary between white (known) and gray (unknown) cells. That boundary is a "frontier." Pick the closest frontier, plan a path to it, and drive there. Repeat until there are no frontiers left.

This is how modern robots explore efficiently. They do not wander randomly; they greedily chase the edge of the unknown.

---

## 6. Obstacle Avoidance: Walking With Your Hands Out

The robot must not crash into chairs, tables, or trash cans. Even though these objects are "static" (they do not move), they are not in the original floor plan.

### The Analogy: Walking Through a Crowded Dining Room at Night

You walk slowly with your arms slightly extended. If your left hand touches a chair, you stop turning left. If your right hand touches a wall, you veer away. You create an invisible "bubble" of personal space around yourself.

In robotics, this bubble is called a **costmap**. LiDAR data is converted into a grid where:

- **Cells with obstacles** get a very high cost (do not enter).
- **Cells near obstacles** get a moderate cost (avoid if possible).
- **Free cells** get zero cost (safe to drive).

When the robot plans a path, it avoids high-cost cells. If a new obstacle appears (someone left a chair in the hallway), the LiDAR sees it, the costmap updates instantly, and the path planner reroutes.

---

## 7. Return-to-Start: Following the String Back

After exploring, the robot must return to its starting position. It cannot drop breadcrumbs. But it has something better.

### The Analogy: Ariadne's Thread in the Labyrinth

In Greek mythology, Ariadne gives Theseus a ball of thread. He ties one end at the entrance and unwinds it as he walks deeper into the Minotaur's labyrinth. After killing the Minotaur, he simply follows the thread back out.

The robot's "thread" is its **entire pose history**. Every second, it records:

> *"At time t = 45 seconds, my coordinates were (x = 2.3 m, y = -1.4 m, heading = 90°)."*

When it is time to return, it has two options:

1. **Backtrack exactly:** Reverse its pose history step by step. This is safe but slow.
2. **Plan a new path:** Use Nav2 (the navigation stack) to compute the shortest collision-free path from its current pose back to the start pose. This is faster and smoother.

We use option 2. The robot says: *"I know where I started. I know where I am now. I have a map of all obstacles. What is the shortest path home that avoids every chair and wall?"* Nav2 answers that question in milliseconds.

---

## 8. Edge Profiling: Why a Mars Rover Cares About Frame Rates

This is the PhD-relevant layer of the project.

### The Analogy: Smartphone Battery Saver Mode

Your phone has a "Low Power Mode." It reduces screen brightness, lowers the CPU speed, and limits background app refreshes. Why? Because your phone only has 3,000 mAh of battery, and you need it to last until you find a charger.

A spacecraft robot has no charger. Worse, its computer is a radiation-hardened CPU that is 10× slower than your laptop. It cannot process every camera frame at 60 FPS. It must be selective.

**Frame decimation** is the simplest optimization:

> Instead of processing every LiDAR scan (10 per second), process every 5th scan (2 per second). In between, estimate position using odometry alone.

Think of it like checking your GPS map:
- **Every 1 second:** High accuracy, high battery drain.
- **Every 5 seconds:** You might drift slightly off the road, but your phone lasts 5× longer.

We measure the tradeoff:
- **Latency per frame** (how long does SLAM take?)
- **Map accuracy** (do walls still line up?)
- **Drift** (how far off is the final pose?)

Then we plot a **latency vs. accuracy curve**. This is a real research artifact. It proves you understand that robotics is not just about making things work — it is about making things work *within constraints*.

---

## 9. Why This Is Not Just a Class Project

This simulation maps a house. But the *same algorithmic stack* maps:

| Application | What Changes? |
|---|---|
| **Mars Rover** | No GPS, dusty cameras, radiation-hardened CPUs, 20-minute communication delay |
| **Lunar Lander** | Terrain-relative navigation = real-time 3D mapping + localization at 30 m/s descent |
| **On-Orbit Servicing** | 6-DoF pose estimation in microgravity; no ground contact for odometry |
| **Satellite Formation Flying** | Relative navigation using cameras + LiDAR between uncooperative objects |

Autonomous delivery robots use SLAM to navigate warehouses. Spacecraft use SLAM to land on worlds without runways. The math is the same. The constraints are stricter.

---

## 10. Summary: The Robot's Brain, Simplified

If you met this robot at a party, it would describe itself like this:

> *"I am a blindfolded person with a pedometer, a spinning laser pointer, and a notepad. I walk around a dark house, counting my steps and lasering the walls. I draw what I see on graph paper. If a chair blocks my path, I feel it with my laser and walk around it. When I think I have seen every room, I look at my notepad, find the shortest path back to the front door, and walk home. Oh, and I am trying to do all of this while using as little phone battery as possible — because my charger is 140 million miles away."*

That is SLAM. That is this project. And that is the foundation of every spacecraft that must think for itself.
