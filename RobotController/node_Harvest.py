import rclpy
from rclpy.node import Node

from std_msgs.msg import String
from std_msgs.msg import Point
from std_msgs.msg import Bool
from MotorTester import MotorController
import time
# model = YOLO("YOLOPencil.pt")


"""
In the future, change so it doesn't send out until the box is first generated
"""


class node_harvest(Node):

    def __init__(self):
        super().__init__('harvest')
        # sets the msg variable to be equal to my custom topic


        # creates a topic that the node can publish to (bounding_box) with the bounding_box message type and sends a max of 10 at any one time
        # self.publisher_ = self.create_publisher(BB, 'bounding_box', 10)
        # self.distance_from_object = self.create_publisher(Float32, 'distance_from_obj', 10)
        # self.vision = self.create_subscription(Float32, 'vision_mode', self.push_distance_to_listener, 10)
        self.crop_cords = self.create_subscription(Point, 'crop_cords', self.beginHarvest, 10)
        self.move_cords = self.create_publisher(Point, 'move_cords', 10)
        self.arm_cords = self.create_publisher(Point, 'arm_cords',10)
        self.isScanning = self.create_publisher(Bool, 'isScanning', 10)

        self.cropData = Point()
        self.cropData.x, self.cropData.y, self.cropData.z = 0,0,0
        self.scanData = Bool()
        self.scanData.data = True
        self.moveData = Point()
        self.moveData.x,self.moveData.y,self.moveData.z = 0,0,0
        self.armData = Point()
        self.armData.x, self.armData.y, self.armData.z = 0, 0, 0
        self.continueScanning = True
        #Basket location relative to arm
        self.basketLoc = Point()
        self.basketLoc.x,self.basketLoc.y,self.basketLoc.z = 1,2,3
        #Default location
        self.defaultLoc = Point()
        self.defaultLoc.x,self.defaultLoc.y,self.defaultLoc.z = 1,2,3

    # method to publishes the bounding box outwards
    def publish_isScanning (self):
        self.isScanning.publish(self.scanData)
    def publish_move_cords(self):
        self.move_cords.publish(self.moveData)
    def publish_arm_cords(self):
        self.arm_cords.publish(self.armData)

    def beginHarvest(self,msg):
        self.continueScanning = False
        self.cropData = msg
        #TODO halt continous movement



    def harvest(self):
        while(True):
            #TODO initiate continous movement
            while(self.continueScanning):
                self.publish_isScanning()
                time.sleep(1)
            #we now have crop location, first attempt IK
            self.armData = self.cropData
            self.publish_arm_cords()
            #go to basket location
            self.armData = self.basketLoc
            self.publish_arm_cords()
            #drop
            #TODO Figure out how to communicate a drop
            #go back to default location
            self.armData = self.defaultLoc
            self.publish_arm_cords()
            #continue moving forward
            self.continousScanning = True




def main(args=None):
    rclpy.init(args=args)

    harvest = node_harvest()
    try:
        rclpy.spin(harvest)
    except KeyboardInterrupt:

        # Destroy the node explicitly
        # (optional - otherwise it will be done automatically
        # when the garbage collector destroys the node object)
        harvest.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
