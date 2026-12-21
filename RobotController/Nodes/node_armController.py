import rclpy
from rclpy.node import Node

from std_msgs.msg import String
from sensor_msgs.msg import Image
from std_msgs.msg import Point
from robot_interfaces.msg import BoundingBox as BB
import cv2
import numpy as np
import torch
from MotorTester import ArmController

torch.backends.cudnn.benchmark = False
from ultralytics import YOLO
from cv_bridge import CvBridge
import message_filters

# model = YOLO("YOLOPencil.pt")
CLASS_NAMES = ["Pencil"]

"""
In the future, change so it doesn't send out until the box is first generated
"""


class node_armController(Node):

    def __init__(self):
        super().__init__('armController')
        # sets the msg variable to be equal to my custom topic

        self.armController = ArmController([None],[None])
        # creates a topic that the node can publish to (bounding_box) with the bounding_box message type and sends a max of 10 at any one time
        # self.publisher_ = self.create_publisher(BB, 'bounding_box', 10)
        # self.distance_from_object = self.create_publisher(Float32, 'distance_from_obj', 10)
        # self.vision = self.create_subscription(Float32, 'vision_mode', self.push_distance_to_listener, 10)
        self.armMotion = self.create_subscription(Point, 'arm_cords', self.moveArm,10)
    # method to publishes the bounding box outwards
    def publish_topic(self):
        self.publisher_.publish(self.msg2)
    def moveArm(self,msg):
        x,y,z = msg.x, msg.y, msg.z
        self.armController.travelArm(x,y,z)

def main(args=None):
    rclpy.init(args=args)

    node_arm = node_armController()
    try:
        rclpy.spin(node_arm)
    except KeyboardInterrupt:

        # Destroy the node explicitly
        # (optional - otherwise it will be done automatically
        # when the garbage collector destroys the node object)
        node_arm.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
