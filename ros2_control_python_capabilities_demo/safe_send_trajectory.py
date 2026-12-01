"""Send an explicitly chosen, small UR joint trajectory and verify the result.

Example (replace Q0...Q5 with six checked positions near the current pose):
  ros2 run ros2_control_python_capabilities_demo safe_send_trajectory \
    --positions Q0 Q1 Q2 Q3 Q4 Q5 --duration 10
"""

import argparse
import math
import sys
import time

from control_msgs.action import FollowJointTrajectory
import rclpy
from rclpy.action import ActionClient
from rclpy.duration import Duration
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.utilities import remove_ros_args
from sensor_msgs.msg import JointState
from trajectory_msgs.msg import JointTrajectoryPoint


UR_JOINTS = (
    'shoulder_pan_joint',
    'shoulder_lift_joint',
    'elbow_joint',
    'wrist_1_joint',
    'wrist_2_joint',
    'wrist_3_joint',
)


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--positions', type=float, nargs=6, required=True,
                        metavar='RAD', help='Six target joint positions in UR joint order (radians)')
    parser.add_argument('--duration', type=float, default=10.0, metavar='SECONDS')
    parser.add_argument('--max-joint-delta', type=float, default=0.25, metavar='RAD',
                        help='Largest allowed change for any joint (default: 0.25 rad)')
    parser.add_argument('--completion-tolerance', type=float, default=0.05, metavar='RAD',
                        help='Maximum final position error for every joint (default: 0.05 rad)')
    parser.add_argument('--controller', default='scaled_joint_trajectory_controller')
    return parser.parse_args(remove_ros_args(args=argv)[1:])


def validate_request(current, target, duration, max_delta, completion_tolerance):
    if len(current) != len(UR_JOINTS) or len(target) != len(UR_JOINTS):
        raise ValueError('Expected six current and six target joint positions')
    if not all(math.isfinite(value) for value in (*current, *target)):
        raise ValueError('Joint positions must be finite numbers')
    if not math.isfinite(duration) or duration < 1.0:
        raise ValueError('Duration must be at least 1 second')
    if not math.isfinite(max_delta) or max_delta <= 0.0:
        raise ValueError('max-joint-delta must be positive and finite')
    if not math.isfinite(completion_tolerance) or completion_tolerance <= 0.0:
        raise ValueError('completion-tolerance must be positive and finite')
    too_far = [(name, target_value - current_value)
               for name, current_value, target_value in zip(UR_JOINTS, current, target)
               if abs(target_value - current_value) > max_delta]
    if too_far:
        details = ', '.join(f'{name}: {delta:+.3f} rad' for name, delta in too_far)
        raise ValueError(f'Joint travel exceeds {max_delta:.3f} rad: {details}')


def wait_for_joint_positions(node, latest, after_seq, timeout=5.0):
    deadline = time.monotonic() + timeout
    while rclpy.ok() and time.monotonic() < deadline:
        rclpy.spin_once(node, timeout_sec=0.1)
        if latest['seq'] > after_seq and all(name in latest['positions'] for name in UR_JOINTS):
            return [latest['positions'][name] for name in UR_JOINTS]
    raise TimeoutError('No fresh /joint_states message with all six UR joints')


def main(argv=None):
    argv = sys.argv if argv is None else argv
    args = parse_args(argv)
    rclpy.init(args=argv)
    node = Node('safe_send_trajectory')
    latest = {'seq': 0, 'positions': {}}

    def on_joint_state(message):
        if len(message.name) != len(message.position):
            return
        latest['positions'] = dict(zip(message.name, message.position))
        latest['seq'] += 1

    node.create_subscription(JointState, '/joint_states', on_joint_state,
                             qos_profile_sensor_data)
    try:
        current = wait_for_joint_positions(node, latest, after_seq=0)
        for name, start, target in zip(UR_JOINTS, current, args.positions):
            node.get_logger().info(
                f'{name}: current={start:+.3f}, target={target:+.3f}, '
                f'change={target - start:+.3f} rad')
        validate_request(current, args.positions, args.duration,
                         args.max_joint_delta, args.completion_tolerance)

        client = ActionClient(node, FollowJointTrajectory,
                              f'/{args.controller}/follow_joint_trajectory')
        if not client.wait_for_server(timeout_sec=5.0):
            raise RuntimeError(f'Action server /{args.controller}/follow_joint_trajectory unavailable')

        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = list(UR_JOINTS)
        goal.trajectory.points = [JointTrajectoryPoint(
            positions=args.positions,
            velocities=[0.0] * len(UR_JOINTS),
            time_from_start=Duration(seconds=args.duration).to_msg(),
        )]
        goal_future = client.send_goal_async(goal)
        rclpy.spin_until_future_complete(node, goal_future)
        goal_handle = goal_future.result()
        if goal_handle is None or not goal_handle.accepted:
            raise RuntimeError('Trajectory goal was rejected by the controller')

        node.get_logger().info('Goal accepted; monitoring result...')
        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(node, result_future)
        result = result_future.result().result
        if result.error_code != FollowJointTrajectory.Result.SUCCESSFUL:
            raise RuntimeError(
                f'Trajectory failed: error_code={result.error_code} {result.error_string}')

        final = wait_for_joint_positions(node, latest, after_seq=latest['seq'])
        missed = [(name, target - actual)
                  for name, target, actual in zip(UR_JOINTS, args.positions, final)
                  if abs(target - actual) > args.completion_tolerance]
        if missed:
            details = ', '.join(f'{name}: {error:+.3f} rad' for name, error in missed)
            raise RuntimeError(f'Robot did not reach target within '
                               f'{args.completion_tolerance:.3f} rad: {details}')
        node.get_logger().info('Trajectory succeeded and all joints reached the requested positions.')
        return 0
    except (TimeoutError, ValueError, RuntimeError) as error:
        node.get_logger().error(str(error))
        return 1
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    sys.exit(main())
