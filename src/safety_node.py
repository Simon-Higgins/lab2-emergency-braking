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

        self.speed=0.0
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

        if self.speed <=0.0:
            return
        self.publisher_ = self.create_publisher(AckermannDriveStamped,'/drive',10)

    def odom_callback(self,odom_msg):
        #Todo Update Current Speed
        self.speed=odom_msg.twist.twist.linear.x

    def scan_callback(self,scan_msg):
        #Todo calculate TTC

        if self.speed <=0.0:
            return

        scan_msg_angle_min = scan_msg.angle_min

        scan_msg_angle_max = scan_msg.angle_max

        scan_msg_angle_increment = scan_msg.angle_increment

        vectorized_angles = np.arange(scan_msg_angle_min,scan_msg_angle_max,
        scan_msg_angle_increment)

        rate_of_range_change = (np.cos(vectorized_angles) * self.speed)
        rate_of_range_change = -1 * rate_of_range_change

        ranges=np.array(scan_msg.ranges)


        range_changes_max = np.max(rate_of_range_change,0.0)
        print(rate_of_range_change)

        

        filtered_range_change = rate_of_range_change[mask]


        filtered_ranges = ranges[mask]



        TTC_values = filtered_ranges / filtered_range_change
        print(np.min(TTC_values))
        
        
        if np.any(TTC_values <= 1):
            ack_msg = AckermannDriveStamped()
            ack_msg.drive.speed = 0.0
            self.publisher_.publish(ack_msg)

        #Todo publish command to brake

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