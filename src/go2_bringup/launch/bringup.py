from os.path import join

from ament_index_python.packages import get_package_share_directory as get_share
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, GroupAction
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node, SetParameter
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource

def static_tf_node(from_link, to_link, x, y, z, yaw, pitch, roll):
    return Node(
        package="tf2_ros",
        executable="static_transform_publisher",
        arguments=[
            str(x),
            str(y),
            str(z),
            str(yaw),
            str(pitch),
            str(roll),
            from_link,
            to_link,
        ],
    )


def robot_description():
    urdf_path = join(get_share("go2_resources"), "urdf/go2.urdf")
    with open(urdf_path, "r") as file:
        urdf_content = file.read()

    return [
        Node(
            package="robot_state_publisher",
            executable="robot_state_publisher",
            name="robot_state_publisher",
            output="screen",
            parameters=[{"robot_description": urdf_content}],
            arguments=[urdf_path],
        ),
        static_tf_node("Head_upper", "camera_link", 0.05, 0.01, 0.07, 0, 0, 0),
    ]


def realsense_description():
    return [
        SetParameter(name="depth_module.emitter_enabled", value=1),
        Node(
            package="realsense2_camera",
            executable="realsense2_camera_node",
            namespace="",
            parameters=[
                {
                    "align_depth.enable": True,
                    "enable_sync": True,
                    "rgb_camera.profile": "640x360x30",
                    "enable_infra1": False,
                    "enable_infra2": False,
                }
            ],
            arguments=["--ros-args", "--log-level", "WARN"],
            output="screen",
        ),
        Node(
            package="depthimage_to_laserscan",
            executable="depthimage_to_laserscan_node",
            remappings=[
                ("depth", "/camera/depth/image_rect_raw"),
                ("depth_camera_info", "/camera/depth/camera_info"),
            ],
            parameters=[
                {
                    "scan_time": 1 / 50,
                    "range_min": 0.3,
                    "range_max": 3.5,
                }
            ],
            output="screen",
        ),
    ]


def hw_description():
    return [
        Node(
            package="go2_cpp_driver",
            executable="driver",
            name="go2_cpp_driver",
            output="screen",
            remappings=[("/cmd_vel", "/cmd_vel_smoothed")],
        ),
        *robot_description(),
        *realsense_description(),
    ]


def rtabmap_description():
    parameters = {
        "frame_id": "camera_link",
        "subscribe_depth": True,
        "subscribe_rgb": True,
        "subscribe_odom": True,
        "approx_sync": True,
        "sync_queue_size": 100,
        "topic_queue_size": 100,
        "wait_for_transform": 0.3,
        "Rtabmap/DetectionRate": "4",
        # "Odom/Strategy": "0",
        # "Rtabmap/Force3DoF": "true",
        # "Rtabmap/DetectionRate": "2",
        # "RGBD/NeighborLinkRefining": "true",
        # "RGBD/ProximityBySpace": "true",
        # "RGBD/ProximityPathMaxNeighbors": "20",
        # "RGBD/LinearUpdate": "0.05",
        # "RGBD/AngularUpdate": "0.05",
        # "Vis/MinInliers": "15",
        # "Vis/CorType": "1",
        # "Mem/NotLinkedNodesKept": "false",
        # "Mem/BadSignaturesIgnored": "true",
        # "Optimizer/Strategy": "2",
        # "Optimizer/Iterations": "20",
        # "Optimizer/Robust": "true",
        # "Grid/FromDepth": "true",
        # "Grid/3D": "false",
    }

    remappings = {
        "rgb/image": "/camera/color/image_raw",
        "rgb/camera_info": "/camera/color/camera_info",
        "depth/image": "/camera/aligned_depth_to_color/image_raw",
    }

    return [
        Node(
            package="rtabmap_slam",
            executable="rtabmap",
            output="screen",
            parameters=[parameters],
            remappings=list(remappings.items()),
            arguments=["--ros-args", "--log-level", "WARN"],
        )
    ]


def nav2_description():
    dir = get_share("go2_bringup")

    params = PathJoinSubstitution([dir, "config", "nav2.yaml"])

    nav2 = get_share("nav2_bringup")

    return [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                [PathJoinSubstitution([nav2, "launch", "navigation_launch.py"])]
            ),
            launch_arguments={
                "params_file": params,
                "autostart": "true",
                "log_level": "WARN",
            }.items(),
        ),
    ]


def slam_toolbox_description():
    dir = get_share("go2_bringup")
    params_path = join(dir, "config", "slam_toolbox.yaml")

    slam_toolbox = get_share("slam_toolbox")

    return [
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                [
                    PathJoinSubstitution(
                        [slam_toolbox, "launch", "online_sync_launch.py"]
                    )
                ]
            ),
            launch_arguments={
                "slam_params_file": params_path,
                "use_sim_time": "false",
            }.items(),
        ),
    ]


def generate_launch_description():
    enable_hw = LaunchConfiguration("hw")
    enable_rtab = LaunchConfiguration("rtab")
    enable_nav2 = LaunchConfiguration("nav2")
    enable_slam_toolbox = LaunchConfiguration("slam_toolbox")

    entities = [
        DeclareLaunchArgument("hw", default_value="false"),
        DeclareLaunchArgument("rtab", default_value="false"),
        DeclareLaunchArgument("nav2", default_value="false"),
        DeclareLaunchArgument("slam_toolbox", default_value="false"),
        GroupAction(
            condition=IfCondition(enable_hw),
            actions=hw_description(),
        ),
        GroupAction(
            condition=IfCondition(enable_rtab),
            actions=rtabmap_description(),
        ),
        GroupAction(
            condition=IfCondition(enable_nav2),
            actions=nav2_description(),
        ),
        GroupAction(
            condition=IfCondition(enable_slam_toolbox),
            actions=slam_toolbox_description(),
        ),
    ]

    return LaunchDescription(entities)
