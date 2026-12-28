import sys
import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from action_msgs.msg import GoalStatus
from my_interfaces.action import CountUp

class CountUpClient(Node):
    def __init__(self, cancel_after_3=False):
        super().__init__('count_up_client')
        self._action_client = ActionClient(self, CountUp, '/count_up')
        self.cancel_after_3 = cancel_after_3
        self.cancel_sent = False
        self.goal_handle = None

    def send_goal(self, target):
        self._action_client.wait_for_server()
        goal_msg = CountUp.Goal()
        goal_msg.target = target
        self.get_logger().info(f'发送目标: {target}')
        return self._action_client.send_goal_async(
            goal_msg,
            feedback_callback=self.feedback_callback
        )

    def feedback_callback(self, feedback_msg):
        count = feedback_msg.feedback.current_count
        self.get_logger().info(f'收到反馈: current_count={count}')

        if (self.cancel_after_3 and count == 3
                and not self.cancel_sent and self.goal_handle is not None):
            self.cancel_sent = True
            self.get_logger().info('已收到第3次反馈，主动发起取消请求')
            self.goal_handle.cancel_goal_async()

def main(args=None):
    rclpy.init(args=args)

    if len(sys.argv) < 2:
        print('用法: ros2 run my_nodes count_client <target> [--cancel]')
        rclpy.shutdown()
        return

    target = int(sys.argv[1])
    cancel_after_3 = ('--cancel' in sys.argv[2:])

    node = CountUpClient(cancel_after_3=cancel_after_3)
    send_future = node.send_goal(target)
    rclpy.spin_until_future_complete(node, send_future)
    goal_handle = send_future.result()

    if goal_handle is None or not goal_handle.accepted:
        node.get_logger().info('目标被拒绝')
        node.destroy_node()
        rclpy.shutdown()
        return

    node.goal_handle = goal_handle
    node.get_logger().info('目标已被接受')

    result_future = goal_handle.get_result_async()
    rclpy.spin_until_future_complete(node, result_future)
    result_response = result_future.result()
    status = result_response.status
    final_count = result_response.result.final_count

    if status == GoalStatus.STATUS_SUCCEEDED:
        node.get_logger().info(f'最终状态: SUCCEEDED, final_count={final_count}')
    elif status == GoalStatus.STATUS_CANCELED:
        node.get_logger().info(f'最终状态: CANCELED, final_count={final_count}')
    else:
        node.get_logger().info(f'最终状态: 其他({status}), final_count={final_count}')

    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()