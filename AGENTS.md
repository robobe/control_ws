# ROS 2 generation rules

For any ROS 2 package or workspace generated in this repository:

1. Always place launch files in `bringup/launch/`.
2. Prefer YAML launch files instead of Python launch files.
3. Only use Python launch files if the user explicitly requests them or if YAML is insufficient.
4. Never place launch files in other packages unless explicitly requested.
5. When create publisher, subscriber or service create const that start with prefix TOPIC_ and the name , then using this const as topic argument