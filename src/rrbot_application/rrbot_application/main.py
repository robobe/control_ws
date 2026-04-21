#!/usr/bin/env python3

from typing import cast

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_default
from sensor_msgs.msg import JointState
from std_msgs.msg import Float64

from rrbot_application.control import PIDController, PIDLimits


JOINT_NAME = "joint1"

TOPIC_SETPOINT = "/setpoint"
TOPIC_CMD_FORCE = "/cmd_force"
TOPIC_JOINT_STATES = "/joint_states"

class JointStateForceController(Node):
    def __init__(self) -> None:
        super().__init__("rrbot_force_controller")

        self.declare_parameter("target_position", 0.0)
        self.declare_parameter("kp", 5.0)
        self.declare_parameter("ki", 0.0)
        self.declare_parameter("kd", 0.5)
        self.declare_parameter("max_force", 50.0)

        self._target_position = (
            self.get_parameter("target_position").get_parameter_value().double_value
        )
        self._last_time = None
        self._pid = PIDController(
            kp=self.get_parameter("kp").get_parameter_value().double_value,
            ki=self.get_parameter("ki").get_parameter_value().double_value,
            kd=self.get_parameter("kd").get_parameter_value().double_value,
            limits=PIDLimits(
                min_output=-self.get_parameter("max_force").get_parameter_value().double_value,
                max_output=self.get_parameter("max_force").get_parameter_value().double_value,
            ),
        )

        self._cmd_force_pub = self.create_publisher(
            Float64,
            TOPIC_CMD_FORCE,
            qos_profile_default,
        )
        self._joint_state_sub = self.create_subscription(
            JointState,
            TOPIC_JOINT_STATES,
            self._joint_state_callback,
            qos_profile_default,
        )
        self._setpoint_sub = self.create_subscription(
            Float64,
            TOPIC_SETPOINT,
            self._setpoint_callback,
            qos_profile_default,
        )

        self.get_logger().info(
            "Listening on 'joint_states' and 'setpoint', and publishing force commands on 'cmd_force'."
        )

    def _setpoint_callback(self, msg: Float64) -> None:
        self._target_position = msg.data
        self._pid.reset()
        self._last_time = None
        

    def _joint_state_callback(self, msg: JointState) -> None:
        joint_names = cast(list[str], msg.name)
        try:
            joint_index = joint_names.index(JOINT_NAME)
        except ValueError:
            self.get_logger().warning(
                f"Joint '{JOINT_NAME}' not found in joint_states message.",
                throttle_duration_sec=5.0,
            )
            return

        position = msg.position[joint_index]
        current_time = self.get_clock().now()

        if self._last_time is None:
            dt = 0.0
        else:
            dt = (current_time - self._last_time).nanoseconds / 1e9
            if dt < 0.0:
                dt = 0.0

        self._last_time = current_time

        self._pid.kp = self.get_parameter("kp").get_parameter_value().double_value
        self._pid.ki = self.get_parameter("ki").get_parameter_value().double_value
        self._pid.kd = self.get_parameter("kd").get_parameter_value().double_value

        max_force = self.get_parameter("max_force").get_parameter_value().double_value
        self._pid.limits.min_output = -max_force
        self._pid.limits.max_output = max_force

        force = self._pid.update(
            setpoint=self._target_position,
            measurement=position,
            dt=dt,
        )

        cmd_msg = Float64()
        cmd_msg.data = force
        self._cmd_force_pub.publish(cmd_msg)

        self.get_logger().debug(
            f"Published force {force:.3f} for joint '{JOINT_NAME}' "
            f"(position={position:.3f}, target={self._target_position:.3f}, dt={dt:.4f})."
        )


def main(args=None) -> None:
    rclpy.init(args=args)
    node = JointStateForceController()

    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
