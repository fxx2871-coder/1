import time
import rclpy
from rclpy.node import Node
from rclpy.action import ActionServer, GoalResponse
from my_interfaces.action import CountUp

class CountUpServer(Node):
    def __init__(self):
        super().__init__('count_up_server')
        self._action_server = ActionServer(
            self,
            CountUp,
            '/count_up',
            execute_callback=self.execute_callback,
            goal_callback=self.goal_callback
        )

    def goal_callback(self, goal_request):
        if goal_request.target <= 0:
            self.get_logger().info(f'拒绝目标: {goal_request.target} (必须大于0)')
            return GoalResponse.REJECT
        self.get_logger().info(f'接受目标: {goal_request.target}')
        return GoalResponse.ACCEPT

    def execute_callback(self, goal_handle):
        target = goal_handle.request.target
        feedback_msg = CountUp.Feedback()
        current = 0

        for i in range(1, target + 1):
            # 每秒分10次检查取消请求，响应更快
            for _ in range(10):
                if goal_handle.is_cancel_requested:
                    goal_handle.canceled()
                    result = CountUp.Result()
                    result.final_count = current
                    self.get_logger().info(
                        f'收到取消请求，停止计数，实际计数: {current}'
                    )
                    return result
                time.sleep(0.1)

            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                result = CountUp.Result()
                result.final_count = current
                self.get_logger().info(
                    f'收到取消请求，停止计数，实际计数: {current}'
                )
                return result

            current = i
            feedback_msg.current_count = current
            goal_handle.publish_feedback(feedback_msg)
            self.get_logger().info(f'当前计数: {current}')

        goal_handle.succeed()
        result = CountUp.Result()
        result.final_count = current
        self.get_logger().info(f'计数完成，final_count={current}')
        return result

def main(args=None):
    rclpy.init(args=args)
    node = CountUpServer()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()