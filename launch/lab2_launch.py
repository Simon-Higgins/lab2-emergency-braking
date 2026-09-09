from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    ld = LaunchDescription()
    return LaunchDescription([
        
        Node(
        package = 'safety_node',
        name='safety',
        executable='safety_node.py',        
        )])
    