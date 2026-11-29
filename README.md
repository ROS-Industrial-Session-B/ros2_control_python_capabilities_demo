# ros2_control_python_capabilities_demo

Short Python examples for ros2_control on ROS 2 Jazzy, used with the ros2_control slides
(ros2_i_training: Basics → ros2_control).

| Script | Launch file | Shows |
| --- | --- | --- |
| [`send_trajectory.py`](ros2_control_python_capabilities_demo/send_trajectory.py) | `send_trajectory.launch.py` | One goal for a joint trajectory controller (`FollowJointTrajectory` action, as MoveIt uses it): interpolation, result code |
| [`send_forward_command.py`](ros2_control_python_capabilities_demo/send_forward_command.py) | `forward_command.launch.py` | One command for a forward command controller (topic): no interpolation, no checks |

## Build

In the `src/` folder of your workspace (e.g. the session B root project):

```bash
git clone git@github.com:ROS-Industrial-Session-B/ros2_control_python_capabilities_demo.git
cd ..
rosdep install --from-paths src/ros2_control_python_capabilities_demo --ignore-src -y
colcon build --symlink-install --packages-select ros2_control_python_capabilities_demo
source install/setup.bash
```

## 1. Start a cell

Mocked UR5e cell (no robot needed):

```bash
ros2 launch simple_ur_cell_bringup start_cell.launch.py use_mock_hardware:=true
```

The same launch file starts the real robot: `robot_ip:=<ip>` instead of `use_mock_hardware:=true`.
Everything below works on both.

The other cells work as well, with their own controller and joint names
(pass them as `controller:=...` and `joints:="[...]"`):

| Cell | Trajectory controller | Joints |
| --- | --- | --- |
| UR5e (`simple_ur_cell`) | `scaled_joint_trajectory_controller` | `shoulder_pan_joint`, `shoulder_lift_joint`, `elbow_joint`, `wrist_1_joint`, `wrist_2_joint`, `wrist_3_joint` |
| Two FR3 (`dual_fr3_cell`) | `left_arm_controller`, `right_arm_controller` | `left_fr3_joint1` ... `left_fr3_joint7` (and `right_`) |
| GP50 (`motoman_gp50_cell`) | `gp50_arm_controller` | `joint_1` ... `joint_6` |
| Piper H (`agx_piper_h_cell`) | `arm_controller` | `joint1` ... `joint6` |

Only the UR cell has a forward command controller (`forward_position_controller`).

## 2. Explore with the CLI

```bash
ros2 control list_hardware_components      # which hardware plugin: mock or the real driver?
ros2 control list_hardware_interfaces      # command and state interfaces, [claimed] or not
ros2 control list_controllers              # type and state of every controller
ros2 topic info /joint_states -v           # who publishes the joint states?
ros2 action list                           # the trajectory controllers' action servers
```

## 3. Move the arm

With a GUI: `ros2 run rqt_joint_trajectory_controller rqt_joint_trajectory_controller`
(choose the controller, enable it, move the sliders).

From Python: one goal, the controller interpolates from the current position.

```bash
ros2 launch ros2_control_python_capabilities_demo send_trajectory.launch.py
ros2 launch ros2_control_python_capabilities_demo send_trajectory.launch.py positions:="[0.5, -1.57, 1.57, -1.57, -1.57, 0.0]" duration:=5.0
```

Write the numbers as floats (`0.0`, not `0`): a list that mixes integers and floats is rejected.

Check the result: `ros2 topic echo /joint_states --once`. The joints are not in the controller's order:
always read the `name` field.

## 4. Tune a controller live: rqt_reconfigure

Send a goal for one joint only:

```bash
ros2 launch ros2_control_python_capabilities_demo send_trajectory.launch.py joints:="[shoulder_pan_joint]" positions:="[0.5]"
```

The goal is **rejected**: by default, a goal must contain all the controller's joints.
Start `ros2 run rqt_reconfigure rqt_reconfigure`, select `scaled_joint_trajectory_controller` and tick
`allow_partial_joints_goal`. Send the same goal again: it is **accepted**.

The controller reads its changeable parameters while running: tolerances (`constraints...`),
`allow_partial_joints_goal`, `cmd_timeout`, ... The others (`joints`, interfaces) are read-only:
changing them needs a reload of the controller. On the command line:
`ros2 param set /scaled_joint_trajectory_controller allow_partial_joints_goal true`.

## 5. Switch controllers

A command interface can be claimed by only one active controller. Send a forward command now:

```bash
ros2 launch ros2_control_python_capabilities_demo forward_command.launch.py values:="[1.0, -1.57, 1.57, -1.57, -1.57, 0.0]"
```

Nothing moves: `forward_position_controller` is inactive. Switch, with
`ros2 run rqt_controller_manager rqt_controller_manager` or:

```bash
ros2 control switch_controllers --deactivate scaled_joint_trajectory_controller --activate forward_position_controller
```

Send the command again: the joints **jump** to the values (no interpolation). Now a trajectory goal is
rejected. Switch back before the next step:

```bash
ros2 control switch_controllers --deactivate forward_position_controller --activate scaled_joint_trajectory_controller
```

> **Real robot:** with a forward command controller, send only small changes from the current position.

## 6. Mock or real hardware

Repeat steps 2 to 4 on the real robot. What is different?

> **Do not run step 5 on the real robot.** Its forward command (and the default values of
> `forward_command.launch.py`) is a large step: the robot would jump there, without interpolation or checks.
> Check the target positions of steps 3 and 4 against the robot's current pose and surroundings first.

- `list_hardware_components`: the plugin of the driver instead of `mock_components/GenericSystem`
- The mock follows every command exactly and at once; the real robot needs time and has tracking errors
- UR: the speed slider of the teach pendant scales the trajectories (`scaled_joint_trajectory_controller`)
