"""One trajectory goal. Example:
ros2 launch ros2_control_python_capabilities_demo send_trajectory.launch.py positions:="[0.5, -1.57, 1.57, -1.57, -1.57, 0.0]"
"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

UR_JOINTS = '[shoulder_pan_joint, shoulder_lift_joint, elbow_joint, wrist_1_joint, wrist_2_joint, wrist_3_joint]'


def generate_launch_description():
    args = {'controller': 'scaled_joint_trajectory_controller', 'joints': UR_JOINTS,
            'positions': '[0.0, -1.57, 1.57, -1.57, -1.57, 0.0]', 'duration': '3.0'}
    return LaunchDescription(
        [DeclareLaunchArgument(name, default_value=value) for name, value in args.items()] + [
            Node(package='ros2_control_python_capabilities_demo', executable='send_trajectory',
                 output='screen', parameters=[{name: LaunchConfiguration(name) for name in args}]),
        ])
