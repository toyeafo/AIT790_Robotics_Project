#!/bin/bash
# Setup script for ROS2 Lyrical + Gazebo Jetty environment
# Source this before working: source setup_env.sh

# ROS2 Lyrical
if [ -f /opt/ros/lyrical/setup.bash ]; then
    source /opt/ros/lyrical/setup.bash
    echo "✓ Sourced ROS2 Lyrical"
else
    echo "✗ ROS2 Lyrical not found at /opt/ros/lyrical/setup.bash"
fi

# Prevent stale RMW overrides from previous failed sessions
unset RMW_IMPLEMENTATION

# Gazebo Jetty (gz-sim)
if [ -f /usr/share/gz/gz-completion.bash ]; then
    source /usr/share/gz/gz-completion.bash 2>/dev/null
fi

# Local workspace (build this after adding packages)
if [ -f /home/toye/Projects/AIT790_Robotics_Project/robot_ws/install/setup.bash ]; then
    source /home/toye/Projects/AIT790_Robotics_Project/robot_ws/install/setup.bash
    echo "✓ Sourced local workspace"
fi

# Colcon extensions (if installed)
export PYTHONWARNINGS=ignore:::setuptools.command.install,ignore:::setuptools.command.easy_install,ignore:::pkg_resources

# TurtleBot3 model selection (required by launch files)
export TURTLEBOT3_MODEL=burger

# Fix for WSL2 mirrored networking mode: use shared-memory DDS transport
# instead of UDP multicast (which fails in mirrored mode)
export FASTRTPS_DEFAULT_PROFILES_FILE=/home/toye/Projects/AIT790_Robotics_Project/fastdds_shm.xml

echo ""
echo "Environment ready. Available commands:"
echo "  ros2                    - ROS2 CLI"
echo "  gz sim                  - Gazebo Jetty simulator"
echo "  colcon build            - Build workspace packages"
