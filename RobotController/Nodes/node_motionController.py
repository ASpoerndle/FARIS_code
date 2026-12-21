import rclpy
from rclpy.node import Node

from std_msgs.msg import String
from std_msgs.msg import Point
from MotorTester import MotorController

# model = YOLO("YOLOPencil.pt")


"""
In the future, change so it doesn't send out until the box is first generated
"""


class node_motionController(Node):

    def __init__(self):
        super().__init__('motion')
        # sets the msg variable to be equal to my custom topic

        self.motorController = MotorController()
        # creates a topic that the node can publish to (bounding_box) with the bounding_box message type and sends a max of 10 at any one time
        # self.publisher_ = self.create_publisher(BB, 'bounding_box', 10)
        # self.distance_from_object = self.create_publisher(Float32, 'distance_from_obj', 10)
        # self.vision = self.create_subscription(Float32, 'vision_mode', self.push_distance_to_listener, 10)
        self.move = self.create_subscription(Point, 'move_cords', self.move, 10)
        self.command = self.create_subscription(String, 'move_command', self.command,10)
    # method to publishes the bounding box outwards
    def publish_topic(self):
        self.publisher_.publish(self.msg2)
    def move(self,msg):
        x,y = msg.x,msg.y
        self.motorController.moveCord([x,y])
    def command(self,msg):
        cmd = msg
        if(cmd == "Face Forward"):
            self.motorController.faceForward()


def main(args=None):
    rclpy.init(args=args)

    node_move = node_motionController()
    try:
        rclpy.spin(node_move)
    except KeyboardInterrupt:

        # Destroy the node explicitly
        # (optional - otherwise it will be done automatically
        # when the garbage collector destroys the node object)
        node_move.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
