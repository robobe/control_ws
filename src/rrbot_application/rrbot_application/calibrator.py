#!/usr/bin/env python3


import threading
import tkinter as tk

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float64

TOPIC_SETPOINT = "/setpoint"
INTERVAL = 1.0  # seconds

class StepGuiNode(Node):
    def __init__(self):
        super().__init__('step_gui_node')

        self.declare_parameter('topic_name', '/setpoint')
        self.declare_parameter('step_a', -1.0)
        self.declare_parameter('step_b', 1.0)

        self.step_a = self.get_parameter('step_a').get_parameter_value().double_value
        self.step_b = self.get_parameter('step_b').get_parameter_value().double_value

        self.publisher_ = self.create_publisher(Float64, TOPIC_SETPOINT, 10)
        self.current_value = self.step_a
        self.timer_ = self.create_timer(INTERVAL, self._publish_current_value)

        self.get_logger().info(
            f'Publishing setpoint on {TOPIC_SETPOINT}, step_a={self.step_a}, step_b={self.step_b}'
        )

    def _publish_current_value(self):
        self.publish_value(self.current_value)

    def publish_value(self, value: float):
        msg = Float64()
        msg.data = value
        self.publisher_.publish(msg)
        self.current_value = value
        self.get_logger().info(f'Published setpoint: {value}')


def ros_spin(node: Node):
    rclpy.spin(node)


def main():
    rclpy.init()
    node = StepGuiNode()

    spin_thread = threading.Thread(target=ros_spin, args=(node,), daemon=True)
    spin_thread.start()

    root = tk.Tk()
    root.title("PID Step Input")

    label_var = tk.StringVar()
    label_var.set(f"Current setpoint: {node.current_value}")

    def send_step_a():
        node.publish_value(node.step_a)
        label_var.set(f"Current setpoint: {node.step_a}")

    def send_step_b():
        node.publish_value(node.step_b)
        label_var.set(f"Current setpoint: {node.step_b}")

    def on_close():
        node.destroy_node()
        rclpy.shutdown()
        root.destroy()

    frame = tk.Frame(root, padx=20, pady=20)
    frame.pack()

    label = tk.Label(frame, textvariable=label_var, font=("Arial", 14))
    label.pack(pady=10)

    btn_a = tk.Button(frame, text=f"Step A ({node.step_a})", width=20, command=send_step_a)
    btn_a.pack(pady=5)

    btn_b = tk.Button(frame, text=f"Step B ({node.step_b})", width=20, command=send_step_b)
    btn_b.pack(pady=5)

    root.protocol("WM_DELETE_WINDOW", on_close)
    root.mainloop()


if __name__ == '__main__':
    main()
