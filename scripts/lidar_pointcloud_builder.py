#!/usr/bin/env python3
"""
Build a 3D point cloud from accumulated 2D LiDAR scans + odometry poses.

Subscribes to /scan (sensor_msgs/LaserScan) and /odom (nav_msgs/Odometry)
during the autonomous exploration run. Each scan is projected into the
odom frame using the robot pose at scan time. Points are accumulated
and saved as a Stanford PLY file (ASCII) on Ctrl-C.

Usage:
    # While Gazebo + SLAM + explorer are running:
    source setup_env.sh
    python3 scripts/lidar_pointcloud_builder.py

Output:
    maps/autonomous_pointcloud.ply

Can be viewed with:
    - MeshLab
    - CloudCompare
    - PyVista (pip install pyvista)
    - Any PLY viewer
"""

import math
import struct
import rclpy
from rclpy.node import Node
from nav_msgs.msg import Odometry
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import TransformStamped
import numpy as np


class LidarPointCloudBuilder(Node):
    def __init__(self):
        super().__init__('lidar_pointcloud_builder')

        # Accumulated points in odom frame: x, y, z
        self.points = []  # list of (x, y, z) tuples
        self.current_pose = None  # (x, y, yaw)
        self.scan_count = 0

        # Subscriptions
        self.create_subscription(Odometry, '/odom', self.odom_callback, 10)
        self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)

        self.get_logger().info('LidarPointCloudBuilder started.')
        self.get_logger().info('Collecting /scan + /odom data...')
        self.get_logger().info('Press Ctrl-C to stop and save PLY.')

    def odom_callback(self, msg: Odometry):
        p = msg.pose.pose.position
        o = msg.pose.pose.orientation
        yaw = 2 * math.atan2(o.z, o.w)
        self.current_pose = (p.x, p.y, yaw)

    def scan_callback(self, msg: LaserScan):
        if self.current_pose is None:
            return

        robot_x, robot_y, robot_yaw = self.current_pose
        angle_min = msg.angle_min
        angle_inc = msg.angle_increment
        ranges = msg.ranges

        n = len(ranges)
        new_points = []
        for i in range(n):
            r = ranges[i]
            if math.isinf(r) or math.isnan(r):
                continue
            # LiDAR returns from angle_min to angle_max
            theta = angle_min + i * angle_inc + robot_yaw
            # 2D scan -> (x, y) in odom frame; z=0 (floor plane)
            x = robot_x + r * math.cos(theta)
            y = robot_y + r * math.sin(theta)
            z = 0.0
            new_points.append((x, y, z))

        self.points.extend(new_points)
        self.scan_count += 1
        if self.scan_count % 30 == 0:
            self.get_logger().info(f'Scans accumulated: {self.scan_count} | Points: {len(self.points)}')

    def save_ply(self, filepath: str):
        """Save as ASCII Stanford PLY."""
        if len(self.points) == 0:
            self.get_logger().warn('No points collected. Nothing to save.')
            return

        header = (
            "ply\n"
            "format ascii 1.0\n"
            f"element vertex {len(self.points)}\n"
            "property float x\n"
            "property float y\n"
            "property float z\n"
            "end_header\n"
        )
        body = "\n".join(f"{x:.6f} {y:.6f} {z:.6f}" for x, y, z in self.points)

        with open(filepath, 'w') as f:
            f.write(header + body + "\n")

        self.get_logger().info(f'Saved PLY: {filepath} ({len(self.points)} points)')

    def save_downsampled_ply(self, filepath: str, voxel_size: float = 0.05):
        """Voxel-grid downsample before saving."""
        if len(self.points) == 0:
            self.save_ply(filepath)
            return

        pts = np.array(self.points)
        # Simple voxel-grid downsample
        voxels = np.round(pts / voxel_size).astype(int)
        unique_voxels = np.unique(voxels, axis=0)
        downsampled = unique_voxels * voxel_size

        header = (
            "ply\n"
            "format ascii 1.0\n"
            f"element vertex {len(downsampled)}\n"
            "property float x\n"
            "property float y\n"
            "property float z\n"
            "end_header\n"
        )
        body = "\n".join(f"{x:.6f} {y:.6f} {z:.6f}" for x, y, z in downsampled)

        with open(filepath, 'w') as f:
            f.write(header + body + "\n")

        self.get_logger().info(
            f'Saved downsampled PLY: {filepath} ({len(pts)} -> {len(downsampled)} points, voxel={voxel_size}m)'
        )


def main():
    rclpy.init(args=None)
    node = LidarPointCloudBuilder()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        out_path = '/home/toye/Projects/AIT790_Robotics_Project/maps/autonomous_pointcloud.ply'
        node.save_downsampled_ply(out_path, voxel_size=0.05)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
