"""Publish one command to a forward command controller: no interpolation, no checks."""
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64MultiArray


def main():
    rclpy.init()
    node = Node('send_forward_command')
    controller = node.declare_parameter('controller', 'forward_position_controller').value
    values = node.declare_parameter('values', [0.0, -1.57, 1.57, -1.57, -1.57, 0.0]).value

    pub = node.create_publisher(Float64MultiArray, f'/{controller}/commands', 10)
    # Wait for the controller's subscriber, otherwise this single message is lost
    for _ in range(50):
        if pub.get_subscription_count() > 0:
            break
        rclpy.spin_once(node, timeout_sec=0.1)
    # One value per joint, in the order of the controller's joints. The joints jump there.
    pub.publish(Float64MultiArray(data=values))
    node.get_logger().info(
        f'sent {values} to /{controller}/commands. Nothing moves? Only an active controller '
        'uses commands (ros2 control list_controllers)')
