5. src/my_nodes/my_nodes/publisher.py
import rclpy
from rclpy.node import Node
from my_interfaces.msg import Num

class NumPublisher(Node):
    def __init__(self):
        super().__init__('num_publisher')
        self.publisher_ = self.create_publisher(Num, 'num_topic', 10)
        self.timer = self.create_timer(1.0, self.timer_callback)
        self.count = 0

    def timer_callback(self):
        msg = Num()
        msg.num1 = 10 + self.count
        msg.num2 = 20 + self.count
        self.count += 1
        self.publisher_.publish(msg)
        self.get_logger().info(f'发布消息: num1={msg.num1}, num2={msg.num2}')

def main(args=None):
    rclpy.init(args=args)
    node = NumPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()