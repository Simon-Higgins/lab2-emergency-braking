from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    ld = LaunchDescription()
    return LaunchDescription([
        
        Node(
        package = 'lab2_pkg',
        name='safety',
        executable='safety_node.py',        
        )])
    