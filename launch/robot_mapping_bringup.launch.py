#!/usr/bin/env python3
"""
Unified launch file for TurtleBot3 mapping project.
Starts Gazebo Sim, spawns a TurtleBot3 Burger, and sets up the ROS-Gazebo bridge.

This uses our custom bridge config (params/burger_bridge_fixed.yaml) which
correctly maps /cmd_vel to geometry_msgs/msg/Twist (standard ROS convention)
instead of TwistStamped.

Usage:
    export TURTLEBOT3_MODEL=burger
    source setup_env.sh
    ros2 launch /home/toye/Projects/AIT790_Robotics_Project/launch/robot_mapping_bringup.launch.py
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import AppendEnvironmentVariable, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node


def generate_launch_description():
    project_dir = '/home/toye/Projects/AIT790_Robotics_Project'
    turtlebot3_gazebo_pkg = get_package_share_directory('turtlebot3_gazebo')
    ros_gz_sim_pkg = get_package_share_directory('ros_gz_sim')

    # TurtleBot3 model selection
    TURTLEBOT3_MODEL = os.environ.get('TURTLEBOT3_MODEL', 'burger')
    model_name = 'turtlebot3_' + TURTLEBOT3_MODEL

    # World file
    world = os.path.join(
        turtlebot3_gazebo_pkg,
        'worlds',
        'turtlebot3_house.world'
    )

    # Robot model file (for spawning)
    model_sdf = os.path.join(
        turtlebot3_gazebo_pkg,
        'models',
        model_name,
        'model.sdf'
    )

    # --- 1. Gazebo server (physics simulation) ---
    gzserver_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_gz_sim_pkg, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={
            'gz_args': f'-r -s -v2 {world}',
            'on_exit_shutdown': 'true'
        }.items()
    )

    # --- 2. Gazebo client (GUI) ---
    gzclient_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(ros_gz_sim_pkg, 'launch', 'gz_sim.launch.py')
        ),
        launch_arguments={
            'gz_args': '-g -v2',
            'on_exit_shutdown': 'true'
        }.items()
    )

    # --- 3. Robot state publisher (TF tree) ---
    robot_state_publisher_cmd = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(turtlebot3_gazebo_pkg, 'launch', 'robot_state_publisher.launch.py')
        ),
        launch_arguments={'use_sim_time': 'true'}.items()
    )

    # --- 4. Spawn the robot into the running Gazebo world ---
    spawn_robot_cmd = Node(
        package='ros_gz_sim',
        executable='create',
        arguments=[
            '-name', TURTLEBOT3_MODEL,
            '-file', model_sdf,
            '-x', '-2.0',
            '-y', '-0.5',
            '-z', '0.01'
        ],
        output='screen',
    )

    # --- 5. ROS-Gazebo bridge (using our fixed config!) ---
    bridge_params = os.path.join(project_dir, 'params', 'burger_bridge_fixed.yaml')
    bridge_cmd = Node(
        package='ros_gz_bridge',
        executable='parameter_bridge',
        arguments=[
            '--ros-args',
            '-p', f'config_file:={bridge_params}',
        ],
        output='screen',
    )

    # --- 6. Optional: camera image bridge (for models with camera) ---
    camera_bridge_cmd = Node(
        package='ros_gz_image',
        executable='image_bridge',
        arguments=['/camera/image_raw'],
        output='screen',
    )

    # Set Gazebo resource path so it can find TurtleBot3 models
    set_env_vars_resources = AppendEnvironmentVariable(
        'GZ_SIM_RESOURCE_PATH',
        os.path.join(turtlebot3_gazebo_pkg, 'models')
    )

    ld = LaunchDescription()

    # Gazebo must start before spawn
    ld.add_action(gzserver_cmd)
    ld.add_action(gzclient_cmd)

    # Ensure model paths are available
    ld.add_action(set_env_vars_resources)

    # Publish TF and spawn robot
    ld.add_action(robot_state_publisher_cmd)
    ld.add_action(spawn_robot_cmd)

    # Bridge between ROS2 and Gazebo topics
    ld.add_action(bridge_cmd)

    # Camera bridge only for models that have cameras (waffle, etc.)
    if TURTLEBOT3_MODEL in ('waffle', 'waffle_pi', 'burger_cam'):
        ld.add_action(camera_bridge_cmd)

    return ld
