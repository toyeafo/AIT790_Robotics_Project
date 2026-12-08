#!/usr/bin/env python3
"""
Generate status-update slides in both PDF (fpdf2) and PPTX formats.
Embeds the saved occupancy grid map (house_map.pgm).
"""

import os
from pathlib import Path

from PIL import Image

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
PROJECT_DIR = Path("/home/toye/Projects/AIT790_Robotics_Project")
MAPS_DIR = PROJECT_DIR / "maps"
PGM_PATH = MAPS_DIR / "autonomous_final_map.pgm"
PNG_PATH = MAPS_DIR / "autonomous_final_map.png"
OUTPUT_DIR = PROJECT_DIR / "presentation"
OUTPUT_DIR.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Convert .pgm -> .png for embedding
# ---------------------------------------------------------------------------
if PGM_PATH.exists():
    img = Image.open(PGM_PATH)
    img.save(PNG_PATH)
    print(f"Converted {PGM_PATH.name} -> {PNG_PATH.name}")
else:
    print(f"WARNING: {PGM_PATH} not found - map image will be omitted.")
    PNG_PATH = None

# ---------------------------------------------------------------------------
# Shared slide content
# ---------------------------------------------------------------------------
SLIDES = [
    {
        "title": "Slide 1: Project Overview & Motivation",
        "body": [
            "Title: Simulated Autonomous Ground Robot for Indoor Topological Mapping with Edge-Compute Profiling",
            "",
            "What We Are Building:",
            "  - Autonomous wheeled robot maps indoor floors (rooms, hallways, doorways, obstacles)",
            "  - Avoids static obstacles and returns to start without human intervention",
            "  - All work in simulation - no physical hardware",
            "",
            "Why This Matters (PhD Trajectory):",
            "  - SLAM / visual odometry = foundations of spacecraft autonomy",
            "  - Planetary rovers (Perseverance) use VO every drive",
            "  - Terrain-Relative Navigation (lunar landing) = mapping + localization in real time",
            "",
            "Tech Stack: ROS2 Lyrical | Gazebo Jetty | TurtleBot3 | SLAM Toolbox | OpenCV / NumPy",
        ],
    },
    {
        "title": "Slide 2: Current State & Week 2 Results",
        "body": [
            "Environment: ROS2 Lyrical + Gazebo Jetty on Ubuntu 26.04 (WSL2)",
            "TurtleBot3 packages, SLAM Toolbox, Nav2 installed and verified",
            "",
            "Major Fix - Message Type Mismatch:",
            "  - Gazebo bridge expected TwistStamped on /cmd_vel",
            "  - Standard ROS teleop publishes Twist",
            "  - Fix: custom burger_bridge_fixed.yaml + unified bringup launch",
            "",
            "Autonomous Frontier Exploration Implemented:",
            "  - Python frontier-explorer node detects frontiers on SLAM map",
            "  - Drives to nearest frontier with reactive obstacle avoidance",
            "  - Explores until no frontiers remain",
            "",
            "Deliverable - Autonomous SLAM Map + 3D Point Cloud:",
            "  - Robot explored turtlebot3_house without keyboard input",
            "  - Occupancy grid saved as autonomous_final_map.pgm",
            "  - Accumulated LiDAR scans -> 3D point cloud (PLY + screenshot)",
            "  - Shows rooms, hallways, doorways, and furniture in metric 3D space",
            "",
            "Sensor Verification:",
            "  /scan   (LiDAR)      ~10 Hz  [OK]",
            "  /odom   (wheel odom) ~30 Hz  [OK]",
            "  /joint_states                 [OK]",
            "  /cmd_vel (bridge sub)          [OK]",
        ],
        "image": str(PNG_PATH) if PNG_PATH and PNG_PATH.exists() else None,
        "image_caption": "Autonomous map: turtlebot3_house explored by frontier algorithm",
    },
    {
        "title": "Slide 3: Roadmap to December 8",
        "body": [
            "Week 2 - Autonomous Exploration:",
            "  - Replace teleop with frontier-based exploration (Nav2 ExploreLite or custom)",
            "  - Goal: robot maps the house without keyboard input",
            "",
            "Week 3 - Semantic Post-Processing:",
            "  - OpenCV / NumPy connected-component analysis on occupancy grid",
            "  - Label: rooms (large blobs), hallways (high aspect ratio), doorways (narrow gaps), obstacles",
            "  - Output: annotated map overlay",
            "",
            "Week 4 - Navigation, Obstacles & Return-to-Start:",
            "  - Nav2 path planning + static obstacle avoidance",
            "  - Return-to-start behavior after coverage threshold met",
            "",
            "Week 5 - Edge Profiling, Demo & Report:",
            "  - CPU constrain with taskset / Docker - 1 core limit",
            "  - Frame decimation: process every Nth scan; dead-reckon in between",
            "  - Plot latency vs. accuracy tradeoff curve",
            "  - Record demo video + write 4-page technical report with 'spacecraft translation'",
            "",
            "Stretch Goals (if core is bulletproof):",
            "  - Offline Gaussian Splatting reconstruction from saved trajectory + camera stream",
        ],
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
        self.cell(0, 10, "AIT 790 - Robotics & Autonomous Systems | Status Update | Toye Anike", align="C")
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

    if slide.get("image") and os.path.exists(slide["image"]):
        pdf.ln(4)
        pdf.set_font("Helvetica", "I", 10)
        pdf.cell(0, 6, slide.get("image_caption", ""), ln=True)
        # fpdf auto-scales; max width 180 mm on A4
        pdf.image(slide["image"], x=15, w=180)

pdf_path = OUTPUT_DIR / "status_update.pdf"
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

    # Image (on slide 2 only, with caption)
    if slide_data.get("image") and os.path.exists(slide_data["image"]):
        # Add caption
        cap_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.0), Inches(6), Inches(0.4))
        cap_tf = cap_box.text_frame
        cap_p = cap_tf.paragraphs[0]
        cap_p.text = slide_data.get("image_caption", "")
        cap_p.font.size = Pt(14)
        cap_p.font.italic = True
        cap_p.font.color.rgb = RGBColor(80, 80, 80)

        # Add image
        left = Inches(0.5)
        top = Inches(4.5)
        height = Inches(2.5)
        slide.shapes.add_picture(slide_data["image"], left, top, height=height)

pptx_path = OUTPUT_DIR / "status_update.pptx"
prs.save(str(pptx_path))
print(f"Generated PPTX: {pptx_path}")

print("\nAll done. Files in:", OUTPUT_DIR)
