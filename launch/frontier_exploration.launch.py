#!/usr/bin/env python3
"""
Launch SLAM Toolbox + Frontier Explorer together.

Assumes Gazebo + TurtleBot3 are already running.

Usage:
    # Terminal 1: Gazebo + robot (must be running)
    ros2 launch AIT790_Robotics_Project robot_mapping_bringup.launch.py

    # Terminal 2: SLAM + autonomous exploration
    ros2 launch AIT790_Robotics_Project frontier_exploration.launch.py
"""

import os
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription, ExecuteProcess
from launch.launch_description_sources import PythonLaunchDescriptionSource
from ament_index_python.packages import get_package_share_directory


def generate_launch_description():
    project_dir = '/home/toye/Projects/AIT790_Robotics_Project'

    # --- 1. SLAM Toolbox (online synchronous) ---
    slam_launch = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(
                get_package_share_directory('slam_toolbox'),
                'launch',
                'online_sync_launch.py'
            )
        ),
        launch_arguments={'use_sim_time': 'true'}.items()
    )

    # --- 2. Frontier Explorer (our custom Python script) ---
    explorer_process = ExecuteProcess(
        cmd=[
            'python3',
            os.path.join(project_dir, 'scripts', 'frontier_explorer.py')
        ],
        output='screen',
        emulate_tty=True,
    )

    ld = LaunchDescription()
    ld.add_action(slam_launch)
    ld.add_action(explorer_process)
    return ld
