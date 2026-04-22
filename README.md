# rrbot_ws

A ROS 2 workspace containing the following packages:
- `rrbot_description`: Robot description and URDF assets
- `rrbot_gazebo`: Gazebo simulation configuration
- `rrbot_bringup`: Launch files and runtime configuration
- `rrbot_application`: Hybrid C++ and Python application support

## Setup

zellij

1. Source ROS 2:
   ```bash
   source /opt/ros/jazzy/setup.bash
   ```

2. Build the workspace:
   ```bash
   cd /home/user/workspaces/rrbot_ws
   colcon build
   source install/setup.bash
   ```

## Usage

Launch Gazebo and the bridge with:

```bash
ros2 launch rrbot_bringup gz.launch.yaml
```

### PID calibration



