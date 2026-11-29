"""Send one goal to a joint trajectory controller and print the result."""
from control_msgs.action import FollowJointTrajectory
import rclpy
from rclpy.action import ActionClient
from rclpy.duration import Duration
from rclpy.node import Node
from trajectory_msgs.msg import JointTrajectoryPoint

UR_JOINTS = ['shoulder_pan_joint', 'shoulder_lift_joint', 'elbow_joint',
             'wrist_1_joint', 'wrist_2_joint', 'wrist_3_joint']


def main():
    rclpy.init()
    node = Node('send_trajectory')
    controller = node.declare_parameter('controller', 'scaled_joint_trajectory_controller').value
    joints = node.declare_parameter('joints', UR_JOINTS).value
    positions = node.declare_parameter('positions', [0.0, -1.57, 1.57, -1.57, -1.57, 0.0]).value
    duration = node.declare_parameter('duration', 3.0).value  # [s] to reach the positions

    goal = FollowJointTrajectory.Goal()
    goal.trajectory.joint_names = joints
    # One point is enough: the controller interpolates from the current joint positions.
    # With velocities (0 = stop at the goal) it uses a cubic spline: smooth start and stop
    goal.trajectory.points = [JointTrajectoryPoint(
        positions=positions, velocities=[0.0] * len(positions),
        time_from_start=Duration(seconds=duration).to_msg())]

    # The same action interface that MoveIt uses
    client = ActionClient(node, FollowJointTrajectory, f'/{controller}/follow_joint_trajectory')
    if not client.wait_for_server(timeout_sec=5.0):
        node.get_logger().error(f'no action server: is {controller} active? (ros2 control list_controllers)')
        return
    future = client.send_goal_async(goal)
    rclpy.spin_until_future_complete(node, future)
    if not future.result().accepted:
        node.get_logger().error('goal rejected: see the output of the controller manager')
        return
    node.get_logger().info('goal accepted, moving...')
    future = future.result().get_result_async()
    rclpy.spin_until_future_complete(node, future)
    result = future.result().result
    # error_code 0 = SUCCESSFUL, negative = e.g. a tolerance was violated
    node.get_logger().info(f'done: error_code={result.error_code} {result.error_string}')
