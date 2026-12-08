#!/usr/bin/env python3
"""
Frontier-based autonomous explorer for TurtleBot3.

Subscribes to the occupancy grid from SLAM Toolbox, detects frontiers
(boundaries between known free space and unknown space), selects the
nearest frontier centroid, and drives toward it using simple scan-based
obstacle avoidance.

Usage:
    export TURTLEBOT3_MODEL=burger
    source setup_env.sh
    ros2 run turtlebot3_gazebo turtlebot3_world.launch.py
    # In another terminal:
    ros2 launch slam_toolbox online_sync_launch.py use_sim_time:=true
    # In another terminal:
    python3 scripts/frontier_explorer.py [--linear-speed 0.3] [--min-frontier-distance 0.8]

Author: Toye Anike
"""

import argparse
import math
import rclpy
from rclpy.node import Node
from nav_msgs.msg import OccupancyGrid, Odometry
from sensor_msgs.msg import LaserScan
from geometry_msgs.msg import Twist, TwistStamped
import numpy as np
import cv2


def parse_cli_args():
    parser = argparse.ArgumentParser(description='Frontier explorer')
    parser.add_argument('--linear-speed', type=float, default=0.15, help='Forward speed (m/s)')
    parser.add_argument('--angular-speed', type=float, default=0.5, help='Turn speed (rad/s)')
    parser.add_argument('--min-obstacle-dist', type=float, default=0.35, help='Obstacle avoidance distance (m)')
    parser.add_argument('--min-frontier-distance', type=float, default=0.5, help='Ignore frontiers closer than this (m)')
    parser.add_argument('--goal-tolerance', type=float, default=0.3, help='Goal reach tolerance (m)')
    parser.add_argument('--update-period', type=float, default=2.0, help='Replan interval (s)')
    return parser.parse_args()


class FrontierExplorer(Node):
    def __init__(self, cli_args):
        super().__init__('frontier_explorer')

        # --- Parameters ---
        self.linear_speed = cli_args.linear_speed
        self.angular_speed = cli_args.angular_speed
        self.min_obstacle_dist = cli_args.min_obstacle_dist
        self.min_frontier_distance = cli_args.min_frontier_distance
        self.goal_tolerance = cli_args.goal_tolerance
        self.update_period = cli_args.update_period
        self.frontier_min_size = 10

        self.get_logger().info(
            f'Params: speed={self.linear_speed}, turn={self.angular_speed}, '
            f'obs={self.min_obstacle_dist}, frontier_min={self.min_frontier_distance}m'
        )

        # --- State ---
        self.map_data = None
        self.map_info = None
        self.current_pose = None
        self.scan_ranges = None
        self.goal_xy = None
        self.state = 'IDLE'  # IDLE, DRIVING, GOAL_REACHED, DONE
        self.last_update_time = self.get_clock().now()
        self._logged_waiting = False

        # --- Publishers / Subscribers ---
        self.cmd_pub = self.create_publisher(TwistStamped, '/cmd_vel', 10)
        self.create_subscription(OccupancyGrid, '/map', self.map_callback, 10)
        self.create_subscription(Odometry, '/odom', self.odom_callback, 10)
        self.create_subscription(LaserScan, '/scan', self.scan_callback, 10)

        # --- Timer for control loop ---
        self.create_timer(0.1, self.control_loop)

        self.get_logger().info('Frontier Explorer initialized. Waiting for /map, /odom, /scan...')

    # -------------------------------------------------------------------------
    # Callbacks
    # -------------------------------------------------------------------------
    def map_callback(self, msg: OccupancyGrid):
        """Receive occupancy grid from SLAM Toolbox."""
        w, h = msg.info.width, msg.info.height
        self.map_data = np.array(msg.data, dtype=np.int8).reshape((h, w))
        self.map_info = msg.info

    def odom_callback(self, msg: Odometry):
        """Track current pose."""
        p = msg.pose.pose.position
        o = msg.pose.pose.orientation
        yaw = 2 * math.atan2(o.z, o.w)
        self.current_pose = (p.x, p.y, yaw)

    def scan_callback(self, msg: LaserScan):
        """Store latest laser scan."""
        self.scan_ranges = np.array(msg.ranges)
        # Replace inf/nan with max range
        self.scan_ranges[np.isinf(self.scan_ranges)] = msg.range_max
        self.scan_ranges[np.isnan(self.scan_ranges)] = msg.range_max

    # -------------------------------------------------------------------------
    # Frontier Detection
    # -------------------------------------------------------------------------
    def find_frontiers(self) -> list:
        """
        Find frontier cells: free cells (-1 < val < occupied_thresh)
        with at least one unknown (-1) neighbor.
        Returns list of (x, y) frontier centroids in meters.
        """
        if self.map_data is None:
            return []

        grid = self.map_data.copy()
        free = (grid >= 0) & (grid < 50)   # 0-49 = free-ish
        unknown = grid == -1

        # Frontier mask: free cells touching unknown
        frontier_mask = free & (
            np.roll(unknown, 1, axis=0) |
            np.roll(unknown, -1, axis=0) |
            np.roll(unknown, 1, axis=1) |
            np.roll(unknown, -1, axis=1)
        )

        # Label connected frontier components using OpenCV
        frontier_mask_uint8 = frontier_mask.astype(np.uint8) * 255
        num_features, labels, stats, centroids_px = cv2.connectedComponentsWithStats(
            frontier_mask_uint8, connectivity=8
        )
        centroids = []
        for i in range(1, num_features):
            area = stats[i, cv2.CC_STAT_AREA]
            if area < self.frontier_min_size:
                continue
            cx_px = centroids_px[i, 0]
            cy_px = centroids_px[i, 1]
            cx_m = self.map_info.origin.position.x + cx_px * self.map_info.resolution
            cy_m = self.map_info.origin.position.y + cy_px * self.map_info.resolution
            centroids.append((cx_m, cy_m))

        return centroids

    def pick_frontier(self, centroids: list) -> tuple:
        """Pick the nearest frontier to current pose (ignoring those too close)."""
        if not centroids or self.current_pose is None:
            return None
        x, y, _ = self.current_pose
        # Filter out frontiers that are too close (already explored)
        far_enough = [
            c for c in centroids
            if math.hypot(c[0]-x, c[1]-y) >= self.min_frontier_distance
        ]
        if not far_enough:
            return None
        best = min(far_enough, key=lambda c: (c[0]-x)**2 + (c[1]-y)**2)
        return best

    # -------------------------------------------------------------------------
    # Navigation Primitives
    # -------------------------------------------------------------------------
    def get_sector_min_dist(self, angle_mid: float, half_width: float) -> float:
        """Return minimum LiDAR reading in a given angular sector (radians)."""
        if self.scan_ranges is None or len(self.scan_ranges) == 0:
            return float('inf')
        n = len(self.scan_ranges)
        # TurtleBot3 LiDAR: 0 = forward, scans 0 to 2*pi counter-clockwise
        # We work with index ranges
        idx_mid = int((angle_mid % (2 * math.pi)) / (2 * math.pi) * n)
        idx_width = int(half_width / (2 * math.pi) * n)
        idx_start = (idx_mid - idx_width) % n
        idx_end = (idx_mid + idx_width) % n
        if idx_start < idx_end:
            sector = self.scan_ranges[idx_start:idx_end]
        else:
            sector = np.concatenate([self.scan_ranges[idx_start:], self.scan_ranges[:idx_end]])
        return float(np.min(sector)) if len(sector) > 0 else float('inf')

    def obstacle_avoidance_twist(self) -> TwistStamped:
        """
        Reactive obstacle avoidance using LiDAR sectors.
        Returns TwistStamped to avoid obstacles while generally heading toward goal.
        """
        cmd = TwistStamped()
        if self.scan_ranges is None:
            return cmd

        # Three sectors: left (-60° to -20°), front (-20° to +20°), right (+20° to +60°)
        # Note: angles in LiDAR frame; 0 = forward
        d_left = self.get_sector_min_dist(math.radians(40), math.radians(30))
        d_front = self.get_sector_min_dist(0.0, math.radians(20))
        d_right = self.get_sector_min_dist(math.radians(-40), math.radians(30))

        # Simple reactive logic
        if d_front < self.min_obstacle_dist:
            # Obstacle ahead — turn toward more open side
            cmd.twist.linear.x = 0.0
            if d_left > d_right:
                cmd.twist.angular.z = self.angular_speed
            else:
                cmd.twist.angular.z = -self.angular_speed
        elif d_left < self.min_obstacle_dist * 0.8:
            # Too close on left — veer right
            cmd.twist.linear.x = self.linear_speed * 0.5
            cmd.twist.angular.z = -self.angular_speed * 0.7
        elif d_right < self.min_obstacle_dist * 0.8:
            # Too close on right — veer left
            cmd.twist.linear.x = self.linear_speed * 0.5
            cmd.twist.angular.z = self.angular_speed * 0.7
        else:
            # Clear ahead — drive forward
            cmd.twist.linear.x = self.linear_speed
            cmd.twist.angular.z = 0.0

        # Fill header with current time and frame
        cmd.header.stamp = self.get_clock().now().to_msg()
        cmd.header.frame_id = 'base_link'
        return cmd

    def heading_to_goal(self) -> float:
        """Return desired heading (yaw) from current pose to goal_xy."""
        if self.current_pose is None or self.goal_xy is None:
            return 0.0
        x, y, yaw = self.current_pose
        gx, gy = self.goal_xy
        return math.atan2(gy - y, gx - x)

    def drive_toward_goal(self) -> TwistStamped:
        """
        Combine goal-seeking with obstacle avoidance.
        """
        cmd = self.obstacle_avoidance_twist()

        # If no immediate obstacle, steer toward goal
        if abs(cmd.twist.angular.z) < 0.1 and cmd.twist.linear.x > 0:
            desired_yaw = self.heading_to_goal()
            x, y, yaw = self.current_pose
            yaw_error = desired_yaw - yaw
            # Normalize to [-pi, pi]
            while yaw_error > math.pi:
                yaw_error -= 2 * math.pi
            while yaw_error < -math.pi:
                yaw_error += 2 * math.pi

            # Add a gentle turn toward goal
            cmd.twist.angular.z = np.clip(yaw_error * 1.5, -self.angular_speed, self.angular_speed)
            cmd.header.stamp = self.get_clock().now().to_msg()

        return cmd

    # -------------------------------------------------------------------------
    # Main Control Loop
    # -------------------------------------------------------------------------
    def control_loop(self):
        now = self.get_clock().now()
        dt = (now - self.last_update_time).nanoseconds / 1e9

        if self.map_data is None or self.current_pose is None or self.scan_ranges is None:
            if not self._logged_waiting:
                self.get_logger().info('Waiting for /map, /odom, /scan before starting exploration...')
                self._logged_waiting = True
            return

        # --- Replan frontiers periodically ---
        if self.state in ('IDLE', 'GOAL_REACHED') and dt > self.update_period:
            centroids = self.find_frontiers()
            if not centroids:
                self.get_logger().info('No frontiers found. Exploration complete!')
                self.state = 'DONE'
            else:
                self.goal_xy = self.pick_frontier(centroids)
                self.state = 'DRIVING'
                self.get_logger().info(
                    f'New goal: ({self.goal_xy[0]:.2f}, {self.goal_xy[1]:.2f}) | '
                    f'{len(centroids)} frontiers total'
                )
            self.last_update_time = now

        # --- Check if goal reached ---
        if self.state == 'DRIVING' and self.goal_xy is not None:
            x, y, _ = self.current_pose
            dist = math.hypot(self.goal_xy[0] - x, self.goal_xy[1] - y)
            if dist < self.goal_tolerance:
                self.get_logger().info('Goal reached. Picking next frontier...')
                self.state = 'GOAL_REACHED'
                self.goal_xy = None
                return

        # --- Publish command ---
        if self.state == 'DRIVING':
            cmd = self.drive_toward_goal()
        elif self.state == 'DONE':
            cmd = TwistStamped()
            cmd.header.stamp = self.get_clock().now().to_msg()
            cmd.header.frame_id = 'base_link'
        else:
            cmd = TwistStamped()
            cmd.header.stamp = self.get_clock().now().to_msg()
            cmd.header.frame_id = 'base_link'

        self.cmd_pub.publish(cmd)


def main():
    cli_args = parse_cli_args()
    rclpy.init(args=None)
    node = FrontierExplorer(cli_args)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
