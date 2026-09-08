#!/usr/bin/env python3
import rclpy 
from rclpy.node import Node
import numpy as np
from sensor_msgs.msg import LaserScan
from nav_msgs.msg import Odometry
from ackermann_msgs.msg import AckermannDriveStamped, AckermannDrive

class SafetyNode(Node):
    """
    The class that handles emergency braking
    """

    def __init__(self):
        super().__init__('safety_node')

        """
        One publisher should publish to the /drive topic with a ackermandrive stamped message.
        You should also subscribe to the /scan topic to get the LaserScan messages and the /ego_racecar/odom topic to get the current speed of vehicle

        The subscribers should use the provided odom_callback and scan_callback as callback methods

        Note that the x component of the linear velocity is the speed
        """

        self.speed=0
        #ToDo create ROS subscribers and publishers

        self.odom_subscription = self.create_subscription(
            Odometry,
            '/ego_racecar/odom',
            self.odom_callback,
            10
        )

        self.laser_subscription = self.create_subscription(
            LaserScan,
            '/scan',
            self.scan_callback,
            10
        )

        self.publisher_ = self.create_publisher(AckermannDriveStamped,'/drive',10)

    def odom_callback(self,odom_msg):
        #Todo Update Current Speed
        self.speed=odom_msg.twist.twist.linear.x

    def scan_callback(self,scan_msg):
        #Todo calculate TTC

        if self.speed <=0:
            return

        scan_msg_angle_min = scan_msg.angle_min

        scan_msg_angle_max = scan_msg.angle_max

        ranges=np.array(scan_msg.ranges)

        vectorized_angles = np.linspace(scan_msg_angle_min,scan_msg_angle_max, num= len(ranges))

        rate_of_range_change = np.cos(vectorized_angles) * -1 * self.speed

        positive_range_changes = np.maximum(rate_of_range_change,0)

        mask = (positive_range_changes > 0.01) & (np.isfinite(ranges))

        ttc = ranges[mask] / positive_range_changes[mask]
        
        if ttc.size != 0:
            print(np.min(ttc))
        print("range min:", np.min(ranges))
        print("range max:", np.max(ranges))
        print("number inf:", np.sum(np.isinf(ranges)))
        print("number finite:", np.sum(np.isfinite(ranges)))
        
        if np.any(ttc <= 1):
            ack_msg = AckermannDriveStamped()
            ack_msg.drive.speed = 0.0
            self.publisher_.publish(ack_msg)
        pass

def main(args=None):
    rclpy.init(args=args)
    safety_node = SafetyNode()
    rclpy.spin(safety_node)

    #Destroy the node
    safety_node.destroy_node()
    rclpy.shutdown()

if __name__ =='__main__':
    main()