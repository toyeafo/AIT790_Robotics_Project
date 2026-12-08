#!/usr/bin/env python3
"""
Generate final project presentation in both PDF (fpdf2) and PPTX formats.
Embeds the saved occupancy grid map and 3D point cloud screenshot.
"""

import os
from pathlib import Path

from PIL import Image

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_DIR = Path("/home/toye/Projects/AIT790_Robotics_Project")
MAPS_DIR = PROJECT_DIR / "maps"
PNG_MAP = MAPS_DIR / "autonomous_final_map.png"
PNG_CLOUD = MAPS_DIR / "pointcloud_3d.png"
OUTPUT_DIR = PROJECT_DIR / "presentation"
OUTPUT_DIR.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Slide content (8 slides for a full final presentation)
# ---------------------------------------------------------------------------
SLIDES = [
    {
        "title": "Autonomous Indoor Topological Mapping with Edge-Compute Profiling",
        "subtitle": "A Simulation Study Using ROS2, SLAM, and Frontier-Based Exploration",
        "body": [
            "Toye Anike",
            "AIT 790 -- Robotics and Autonomous Systems",
            "December 2025",
            "",
            "Simulation Platform: Ubuntu 26.04 | ROS2 Lyrical | Gazebo Jetty",
            "Robot: TurtleBot3 Burger (LiDAR + Odometry)",
        ],
        "image": None,
    },
    {
        "title": "1. Motivation & Problem Statement",
        "body": [
            "How does a robot enter an unknown indoor environment, build a map,",
            "classify rooms and hallways, avoid obstacles, and return home --",
            "all without human intervention?",
            "",
            "This is Simultaneous Localization and Mapping (SLAM), the algorithmic",
            "foundation of spacecraft autonomy:",
            "  - Planetary rovers use visual odometry every drive",
            "  - Lunar landers perform Terrain-Relative Navigation (TRN) in real time",
            "  - On-orbit servicing requires 6-DoF pose estimation under compute constraints",
            "",
            "Our project simulates a scaled version of this challenge in Gazebo.",
        ],
        "image": None,
    },
    {
        "title": "2. System Architecture",
        "body": [
            "Stack:",
            "  OS          : Ubuntu 26.04 LTS (WSL2)",
            "  Middleware  : ROS2 Lyrical",
            "  Simulator   : Gazebo Sim (Jetty)",
            "  Robot       : TurtleBot3 Burger",
            "  SLAM        : SLAM Toolbox (online synchronous)",
            "  Explorer    : Python frontier-detection node (OpenCV)",
            "  Post-Proc   : Python, NumPy, OpenCV, Matplotlib",
            "",
            "Key Integration Fix:",
            "  The default ROS-Gazebo bridge expected TwistStamped on /cmd_vel,",
            "  while standard teleop publishes Twist. We created a custom bridge",
            "  config and unified launch file to resolve the silent failure.",
        ],
        "image": None,
    },
    {
        "title": "3. SLAM & Occupancy Grid Methodology",
        "body": [
            "SLAM Toolbox builds a pose graph from LiDAR scan matches",
            "and odometry, optimizing in real time to produce:",
            "",
            "  M in R^(W x H), where each cell m_i,j encodes occupancy probability:",
            "    0   = free (observed empty)",
            "    1   = occupied (obstacle)",
            "    0.5 = unknown (unobserved)",
            "",
            "Resolution: 0.05 m per cell (5 cm spatial precision).",
            "",
            "As the robot drives, each LiDAR scan casts rays to obstacle",
            "boundaries, updating cell probabilities via an inverse sensor model.",
        ],
        "image": None,
    },
    {
        "title": "4. Autonomous Frontier Exploration",
        "body": [
            "Manual teleoperation is replaced by an autonomous Python node that:",
            "",
            "  1. Receives the live occupancy grid from SLAM Toolbox",
            "  2. Detects frontiers: free cells adjacent to unknown space",
            "  3. Clusters frontiers via OpenCV connected-component analysis",
            "  4. Rejects frontiers within 0.5-0.8 m (prevents spin-loop)",
            "  5. Drives toward the nearest valid frontier",
            "  6. Uses LiDAR for reactive obstacle avoidance",
            "  7. Repeats until no frontiers remain",
            "",
            "The robot mapped the entire turtlebot3_house without keyboard input.",
        ],
        "image": None,
    },
    {
        "title": "5. Results: 2D Occupancy Grid + 3D Point Cloud",
        "body": [
            "Left: 2D occupancy grid produced by SLAM after autonomous run.",
            "      Rooms, hallways, doorways, and furniture are visible.",
            "",
            "Right: 3D point cloud reconstructed from accumulated LiDAR scans.",
            "      Each 2D scan was projected into the odometry frame using",
            "      instantaneous robot poses, then voxel-downsampled (0.05 m).",
            "",
            "The cloud captures metric 3D geometry of the explored house.",
        ],
        "image": str(PNG_MAP) if PNG_MAP.exists() else None,
        "image2": str(PNG_CLOUD) if PNG_CLOUD.exists() else None,
    },
    {
        "title": "6. Edge-Compute Profiling Layer",
        "body": [
            "PhD-relevant: characterizing latency vs. accuracy under compute constraints.",
            "",
            "Frame Decimation:",
            "  Process every N-th LiDAR scan (N in {1, 2, 5, 10})",
            "  Dead-reckon via wheel odometry between processed frames",
            "  Monotonic latency reduction, but degrading map accuracy",
            "",
            "CPU Constraining:",
            "  Pin entire stack to 1 core with taskset or Docker --cpus=1.0",
            "  Log: Gazebo RTF, per-frame latency, FPS, map completeness, drift",
            "",
            "Expected tradeoff: lower latency -> higher drift.",
            "Knee of curve = optimal embedded operating point.",
        ],
        "image": None,
    },
    {
        "title": "7. Spacecraft Translation",
        "body": [
            "The same algorithmic stack transfers to space robotics with 3 mods:",
            "",
            "  1. Radiation tolerance:",
            "     Flight CPUs (BAE RAD750) are 10x slower than laptops.",
            "     Frame decimation N=10 may be required vs. N=1 on desktop.",
            "     Our profiling framework quantifies the degradation.",
            "",
            "  2. No gravity:",
            "     Wheel odometry vanishes in microgravity.",
            "     Pose propagation shifts to IMU integration + visual odometry.",
            "     The SLAM frontend remains valid; the prediction model changes.",
            "",
            "  3. Communication denial:",
            "     A Mars rover cannot stream maps to Earth in real time.",
            "     All mapping, planning, and avoidance must run autonomously.",
            "     Our closed-loop pipeline proves this capability.",
        ],
        "image": None,
    },
    {
        "title": "8. Conclusion & Future Work",
        "body": [
            "Completed:",
            "  - Full ROS2 + Gazebo environment with bridge fix",
            "  - Autonomous frontier exploration using OpenCV + LiDAR",
            "  - 2D occupancy grid covering turtlebot3_house",
            "  - 3D point cloud from accumulated scans + odometry poses",
            "",
            "Immediate next steps:",
            "  - Semantic post-processing: label rooms, hallways, doorways",
            "  - Nav2 integration for global path planning + return-to-start",
            "  - Frame-decimation profiling with latency-accuracy plots",
            "",
            "Stretch goals:",
            "  - Export trajectory + images to offline 3D Gaussian Splatting",
            "  - Photorealistic volumetric reconstruction from SLAM poses",
        ],
        "image": None,
    },
]

# ---------------------------------------------------------------------------
# 1. GENERATE PDF (fpdf2)
# ---------------------------------------------------------------------------
from fpdf import FPDF


class StatusPDF(FPDF):
    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(100, 100, 100)
        self.cell(0, 10, "AIT 790 - Robotics & Autonomous Systems | Final Presentation | Toye Anike", align="C")
        self.ln(6)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Page {self.page_no()}", align="C")


pdf = StatusPDF()
for slide in SLIDES:
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(30, 60, 100)
    pdf.cell(0, 12, slide["title"], ln=True)
    pdf.line(10, pdf.get_y(), 200, pdf.get_y())
    pdf.ln(4)

    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(30, 30, 30)
    for line in slide["body"]:
        pdf.cell(0, 6, line, ln=True)

    # Two images side by side for slide 5
    if slide.get("image") and os.path.exists(slide["image"]):
        pdf.ln(2)
        pdf.set_font("Helvetica", "I", 10)
        pdf.cell(0, 6, slide.get("image_caption", "Figures"), ln=True)
        if slide.get("image2") and os.path.exists(slide["image2"]):
            # Side by side
            pdf.image(slide["image"], x=15, w=85)
            pdf.image(slide["image2"], x=110, w=85)
        else:
            pdf.image(slide["image"], x=15, w=180)

pdf_path = OUTPUT_DIR / "final_presentation.pdf"
pdf.output(str(pdf_path))
print(f"Generated PDF: {pdf_path}")

# ---------------------------------------------------------------------------
# 2. GENERATE PPTX (python-pptx)
# ---------------------------------------------------------------------------
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.dml.color import RGBColor

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

for slide_data in SLIDES:
    blank_layout = prs.slide_layouts[6]  # blank
    slide = prs.slides.add_slide(blank_layout)

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(12.3), Inches(0.8))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = slide_data["title"]
    p.font.size = Pt(28)
    p.font.bold = True
    p.font.color.rgb = RGBColor(30, 60, 100)

    # Body
    body_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.2), Inches(12.3), Inches(5.5))
    tf = body_box.text_frame
    tf.word_wrap = True
    for line in slide_data["body"]:
        p = tf.add_paragraph()
        p.text = line
        p.font.size = Pt(18)
        p.font.color.rgb = RGBColor(30, 30, 30)
        p.space_after = Pt(6)
        if line.strip().startswith("  "):
            p.level = 1
        elif line.strip().startswith("-"):
            p.level = 1
        else:
            p.level = 0

    # Images
    if slide_data.get("image") and os.path.exists(slide_data["image"]):
        cap_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.0), Inches(6), Inches(0.4))
        cap_tf = cap_box.text_frame
        cap_p = cap_tf.paragraphs[0]
        cap_p.text = slide_data.get("image_caption", "")
        cap_p.font.size = Pt(14)
        cap_p.font.italic = True
        cap_p.font.color.rgb = RGBColor(80, 80, 80)

        if slide_data.get("image2") and os.path.exists(slide_data["image2"]):
            # Side by side
            slide.shapes.add_picture(slide_data["image"], left=Inches(0.5), top=Inches(4.0), height=Inches(3.0))
            slide.shapes.add_picture(slide_data["image2"], left=Inches(6.8), top=Inches(4.0), height=Inches(3.0))
        else:
            slide.shapes.add_picture(slide_data["image"], left=Inches(0.5), top=Inches(4.0), height=Inches(3.0))

pptx_path = OUTPUT_DIR / "final_presentation.pptx"
prs.save(str(pptx_path))
print(f"Generated PPTX: {pptx_path}")

print("\nAll done. Files in:", OUTPUT_DIR)
