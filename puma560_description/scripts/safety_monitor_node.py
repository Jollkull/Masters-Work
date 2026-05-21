#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32, String, Bool

ZONE_GREEN  = 1.5   
ZONE_YELLOW = 0.5

class SafetyMonitor(Node):
    def __init__(self):
        super().__init__('safety_monitor')
        
        self.sub = self.create_subscription(
            Float32, '/human_distance', self.distance_callback, 10)
        
        self.zone_pub   = self.create_publisher(String, '/safety/zone', 10)
        self.stop_pub   = self.create_publisher(Bool, '/safety/stop', 10)
        self.speed_pub  = self.create_publisher(Float32, '/safety/speed_scale', 10)
        
        self.get_logger().info('Safety Monitor loaded')

    def distance_callback(self, msg):
        distance = msg.data
        
        zone_msg   = String()
        stop_msg   = Bool()
        speed_msg  = Float32()

        if distance > ZONE_GREEN:
            zone_msg.data  = 'GREEN'
            stop_msg.data  = False
            speed_msg.data = 1.0
            self.get_logger().info(f'Green зzone — distance: {distance:.2f}m')

        elif distance > ZONE_YELLOW:
            scale = (distance - ZONE_YELLOW) / (ZONE_GREEN - ZONE_YELLOW)
            scale = max(0.1, scale)
            zone_msg.data  = 'YELLOW'
            stop_msg.data  = False
            speed_msg.data = scale
            self.get_logger().warn(f'Yellow zone — distance: {distance:.2f}m, Speed: {scale:.0%}')

        else:
            zone_msg.data  = 'RED'
            stop_msg.data  = True
            speed_msg.data = 0.0
            self.get_logger().error(f'Red zone — STOP! Distance {distance:.2f}m')

        self.zone_pub.publish(zone_msg)
        self.stop_pub.publish(stop_msg)
        self.speed_pub.publish(speed_msg)

def main(args=None):
    rclpy.init(args=args)
    node = SafetyMonitor()
    rclpy.spin(node)
    rclpy.shutdown()

if __name__ == '__main__':
    main()