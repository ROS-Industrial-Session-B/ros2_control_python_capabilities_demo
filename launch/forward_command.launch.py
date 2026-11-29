"""One forward command (the controller must be active). Example:
ros2 launch ros2_control_python_capabilities_demo forward_command.launch.py values:="[0.2, -1.57, 1.57, -1.57, -1.57, 0.0]"
"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    args = {'controller': 'forward_position_controller', 'values': '[0.0, -1.57, 1.57, -1.57, -1.57, 0.0]'}
    return LaunchDescription(
        [DeclareLaunchArgument(name, default_value=value) for name, value in args.items()] + [
            Node(package='ros2_control_python_capabilities_demo', executable='send_forward_command',
                 output='screen', parameters=[{name: LaunchConfiguration(name) for name in args}]),
        ])
