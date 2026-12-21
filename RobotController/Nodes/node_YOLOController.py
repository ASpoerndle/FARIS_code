import rclpy
from rclpy.node import Node
import pyrealsense2 as rs
from std_msgs.msg import String
from sensor_msgs.msg import Image
from std_msgs.msg import Point
from std_msgs.msg import Bool
from robot_interfaces.msg import BoundingBox as BB
import cv2
import numpy as np
import torch

torch.backends.cudnn.benchmark = False
from ultralytics import YOLO
from cv_bridge import CvBridge
import message_filters

# model = YOLO("YOLOPencil.pt")


CLASS_NAMES = ['Radish', 'Tomato0']


"""
In the future, change so it doesn't send out until the box is first generated
"""


class node_YOLOController(Node):

    def __init__(self):
        super().__init__('YOLO')
        # sets the msg variable to be equal to my custom topic
        """
        CAMERA SETUP
        """
        self.model = YOLO("/home/aidan/ros2_humble/src/RobotController/RobotController/best.pt")
        # CLASS_NAMES = ["radish","tomato"]
        # creates a topic that the node can publish to (bounding_box) with the bounding_box message type and sends a max of 10 at any one time
        self.bridge = CvBridge()
        self.synced_cam_data = message_filters.ApproximateTimeSynchronizer(
            [self.raw_image, self.depth_image],
            queue_size=10,
            slop=0.1  # time delay idk why they call it slop seems kinda strange ngl
        )
        self.synced_cam_data.registerCallback(self.get_data_from_topic)

        #sub/pub
        """
        SUBS FROM REALSENSE CAMERA
        """
        self.raw_image = message_filters.Subscriber(self, Image, '/camera/camera/color/image_raw')
        self.depth_image = message_filters.Subscriber(self, Image, '/camera/camera/depth/image_rect_raw')
        # self.sub_a = message_filters.Subscriber(self, PoseStamped, 'robot/pose_left')
        self.isScanning = self.create_subscription(Bool,'isScanning', self.scan_for_crops, 10)
        self.crop_cords = self.create_publisher(Point, 'crop_cords', 10)
        self.msg = Point()

    # method to publishes the bounding box outwards
    def publish_crop_cords(self):
        self.crop_cords.publish(self.msg)

    # uses the data from the /color/image_raw topic and puts it in the YOLO model and gets the bounding box coordinates
    def scan_for_crops(self, raw_image, depth_image):
        cv2image = self.bridge.imgmsg_to_cv2(raw_image, "bgr8")
        cv2image = cv2.resize(cv2image, (848, 480))
        results = self.model(cv2image, verbose=False, device='cpu')
        cords = self.grab_cords(results, score_threshold=0.66)
        if ((not cords == None)):
            x1, x2, y1, y2 = cords
            if (x1 == 0):
                return
            cv_depth_image = self.bridge.imgmsg_to_cv2(depth_image, desired_encoding='passthrough')
            center_x = int((x1 + x2) / 2)
            center_y = int((y1 + y2) / 2)

            # Get distance at the center point (in meters)
            # We use try/except because if the center is out of frame, it throws an error
            try:
                dis = cv_depth_image.get_distance(center_x, center_y)
                depth_intrinsics = cv_depth_image.profile.as_video_stream_profile().get_intrinsics()

                if dis > 0:
                    point_3d = rs.rs2_deproject_pixel_to_point(depth_intrinsics, [center_x, center_y], dis)
                    #TODO Publish 3D point

                    self.msg.x,self.msg.y,self.msg.z = point_3d
                    self.publish_crop_cords()
                else:
                    print("Depth measurement invalid at this pixel.")
            except Exception as e:
                pass


def main(args=None):
    rclpy.init(args=args)

    yolo_node = node_YOLOController()
    try:
        rclpy.spin(yolo_node)
    except KeyboardInterrupt:

        # Destroy the node explicitly
        # (optional - otherwise it will be done automatically
        # when the garbage collector destroys the node object)
        yolo_node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
