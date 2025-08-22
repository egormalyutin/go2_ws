from os.path import join, dirname
import yaml


min_vel = [-0.25, -0.5, -2.0]
max_vel = [1.0, 0.5, 2.0]
max_speed = 1.0

max_acc = [1.0, 0.5, 2.0]
max_dec = [-1.0, -0.5, -2.0]

bt_navigator = {
    "global_frame": "map",
    "robot_base_frame": "base_link",
    "odom_topic": "/odom",
    "bt_loop_duration": 10,
    "default_server_timeout": 20,
    "wait_for_service_timeout": 1000,
    "action_server_result_timeout": 900.0,
    "navigators": [
        "navigate_to_pose",
        "navigate_through_poses",
    ],
    "navigate_to_pose": {
        "plugin": "nav2_bt_navigator::NavigateToPoseNavigator",
    },
    "navigate_through_poses": {
        "plugin": "nav2_bt_navigator::NavigateThroughPosesNavigator",
    },
    "error_code_names": [
        "compute_path_error_code",
        "follow_path_error_code",
    ],
}


planner_server = {
    "expected_planner_frequency": 20.0,
    "planner_plugins": ["GridBased"],
    "costmap_update_timeout": 1.0,
    "GridBased": {
        "plugin": "nav2_navfn_planner::NavfnPlanner",
        "tolerance": 0.5,
        "use_astar": False,
        "allow_unknown": True,
    },
}

controller_server = {
    "use_sim_time": False,
    "controller_frequency": 3.0,
    "min_x_velocity_threshold": 0.001,
    "min_y_velocity_threshold": 0.001,
    "min_theta_velocity_threshold": 0.001,
    "failure_tolerance": 0.3,
    "progress_checker_plugin": "progress_checker",
    "goal_checker_plugins": ["general_goal_checker"],
    "controller_plugins": ["FollowPath"],
    "progress_checker": {
        "plugin": "nav2_controller::SimpleProgressChecker",
        "required_movement_radius": 0.1,
        "movement_time_allowance": 10.0,
    },
    "general_goal_checker": {
        "stateful": True,
        "plugin": "nav2_controller::SimpleGoalChecker",
        "xy_goal_tolerance": 0.25,
        "yaw_goal_tolerance": 0.25,
    },
    "FollowPath": {
        "plugin": "dwb_core::DWBLocalPlanner",
        "debug_trajectory_details": True,
        "min_vel_x": min_vel[0],
        "max_vel_x": max_vel[0],
        "min_vel_y": min_vel[1],
        "max_vel_y": max_vel[1],
        "min_speed_xy": 0.0,
        "max_speed_xy": max_speed,
        "min_vel_theta": min_vel[2],
        "max_vel_theta": max_vel[2],
        "min_speed_theta": 0.0,
        "acc_lim_x": max_acc[0],
        "decel_lim_x": max_dec[0],
        "acc_lim_y": max_acc[1],
        "decel_lim_y": max_dec[1],
        "acc_lim_theta": max_acc[2],
        "decel_lim_theta": max_dec[2],
        "vx_samples": 20,
        "vy_samples": 20,
        "vtheta_samples": 20,
        "sim_time": 1.0,
        "linear_granularity": 0.05,
        "angular_granularity": 0.05,
        "transform_tolerance": 0.2,
        "xy_goal_tolerance": 0.5,
        "trans_stopped_velocity": 0.25,
        "short_circuit_trajectory_evaluation": False,
        "stateful": True,
        "critics": [
            "RotateToGoal",
            "Oscillation",
            "BaseObstacle",
            "GoalAlign",
            "PathAlign",
            "PathDist",
            "GoalDist",
        ],
        "BaseObstacle.scale": 0.02,
        "PathAlign.scale": 12.0,
        "PathAlign.forward_point_distance": 0.1,
        "GoalAlign.scale": 8.0,
        "GoalAlign.forward_point_distance": 0.1,
        "PathDist.scale": 32.0,
        "GoalDist.scale": 24.0,
        "RotateToGoal.scale": 32.0,
        "RotateToGoal.slowing_factor": 5.0,
        "RotateToGoal.lookahead_time": -1.0,
    },
}

velocity_smoother = {
    "smoothing_frequency": 20.0,
    "scale_velocities": False,
    "feedback": "OPEN_LOOP",
    "max_velocity": max_vel,
    "min_velocity": min_vel,
    "max_accel": max_acc,
    "max_decel": max_dec,
    "odom_topic": "odom",
    "odom_duration": 0.1,
    "deadband_velocity": [0.0, 0.0, 0.0],
    "velocity_timeout": 1.0,
}

local_costmap = {
    "update_frequency": 5.0,
    "publish_frequency": 2.0,
    "global_frame": "odom",
    "robot_base_frame": "base_link",
    "rolling_window": True,
    "width": 3,
    "height": 3,
    "resolution": 0.05,
    "footprint": "[ [0.38, 0.18], [-0.38, 0.18], [-0.38, -0.18], [0.38, -0.18] ]",
    "plugins": ["voxel_layer", "inflation_layer"],
    "inflation_layer": {
        "plugin": "nav2_costmap_2d::InflationLayer",
        "cost_scaling_factor": 3.0,
        "inflation_radius": 0.35,
    },
    "voxel_layer": {
        "plugin": "nav2_costmap_2d::VoxelLayer",
        "enabled": True,
        "publish_voxel_map": True,
        "origin_z": 0.0,
        "z_resolution": 0.05,
        "z_voxels": 16,
        "max_obstacle_height": 2.0,
        "mark_threshold": 0,
        "observation_sources": "scan",
        "scan": {
            "topic": "/scan",
            "max_obstacle_height": 2.0,
            "clearing": True,
            "marking": True,
            "data_type": "LaserScan",
            "raytrace_max_range": 3.0,
            "raytrace_min_range": 0.0,
            "obstacle_max_range": 2.5,
            "obstacle_min_range": 0.0,
        },
    },
    "static_layer": {
        "plugin": "nav2_costmap_2d::StaticLayer",
        "map_subscribe_transient_local": True,
    },
    "always_send_full_costmap": True,
}


global_costmap = {
    "update_frequency": 1.0,
    "publish_frequency": 1.0,
    "global_frame": "map",
    "robot_base_frame": "base_link",
    "resolution": 0.05,
    "track_unknown_space": True,
    "footprint": "[ [0.38, 0.18], [-0.38, 0.18], [-0.38, -0.18], [0.38, -0.18] ]",
    "plugins": ["obstacle_layer", "static_layer", "inflation_layer"],
    "obstacle_layer": {
        "plugin": "nav2_costmap_2d::ObstacleLayer",
        "enabled": True,
        "clearing": True,
        "observation_sources": "scan",
        "scan": {
            "topic": "/scan",
            "max_obstacle_height": 2.0,
            "clearing": True,
            "marking": True,
            "data_type": "LaserScan",
            "raytrace_max_range": 3.0,
            "raytrace_min_range": 0.0,
            "obstacle_max_range": 2.5,
            "obstacle_min_range": 0.0,
        },
    },
    "static_layer": {
        "plugin": "nav2_costmap_2d::StaticLayer",
        "map_subscribe_transient_local": True,
    },
    "inflation_layer": {
        "plugin": "nav2_costmap_2d::InflationLayer",
        "cost_scaling_factor": 3.0,
        "inflation_radius": 0.35,
    },
    "always_send_full_costmap": True,
}

map_saver = {
    "save_map_timeout": 5.0,
    "free_thresh_default": 0.25,
    "occupied_thresh_default": 0.65,
    "map_subscribe_transient_local": True,
}

smoother_server = {
    "smoother_plugins": ["simple_smoother"],
    "simple_smoother": {
        "plugin": "nav2_smoother::SimpleSmoother",
        "tolerance": 1e-10,
        "max_its": 1000,
        "do_refinement": True,
    },
}

behavior_server = {
    "local_costmap_topic": "local_costmap/costmap_raw",
    "global_costmap_topic": "global_costmap/costmap_raw",
    "local_footprint_topic": "local_costmap/published_footprint",
    "global_footprint_topic": "global_costmap/published_footprint",
    "cycle_frequency": 10.0,
    "behavior_plugins": [
        "spin",
        "backup",
        "drive_on_heading",
        "assisted_teleop",
        "wait",
    ],
    "spin": {"plugin": "nav2_behaviors::Spin"},
    "backup": {"plugin": "nav2_behaviors::BackUp"},
    "drive_on_heading": {"plugin": "nav2_behaviors::DriveOnHeading"},
    "wait": {"plugin": "nav2_behaviors::Wait"},
    "assisted_teleop": {"plugin": "nav2_behaviors::AssistedTeleop"},
    "local_frame": "odom",
    "global_frame": "map",
    "robot_base_frame": "base_link",
    "transform_tolerance": 0.1,
    "simulate_ahead_time": 2.0,
    "max_rotational_vel": 1.0,
    "min_rotational_vel": 0.4,
    "rotational_acc_lim": 3.2,
}

waypoint_follower = {
    "loop_rate": 20,
    "stop_on_failure": False,
    "action_server_result_timeout": 900.0,
    "waypoint_task_executor_plugin": "wait_at_waypoint",
    "wait_at_waypoint": {
        "plugin": "nav2_waypoint_follower::WaitAtWaypoint",
        "enabled": True,
        "waypoint_pause_duration": 200,
    },
}

collision_monitor = {
    "base_frame_id": "base_footprint",
    "odom_frame_id": "odom",
    "cmd_vel_in_topic": "cmd_vel_smoothed",
    "cmd_vel_out_topic": "cmd_vel",
    "state_topic": "collision_monitor_state",
    "transform_tolerance": 0.2,
    "source_timeout": 1.0,
    "base_shift_correction": True,
    "stop_pub_timeout": 2.0,
    "polygons": ["FootprintApproach"],
    "FootprintApproach": {
        "type": "polygon",
        "action_type": "approach",
        "footprint_topic": "/local_costmap/published_footprint",
        "time_before_collision": 1.2,
        "simulation_time_step": 0.1,
        "min_points": 6,
        "visualize": False,
        "enabled": True,
    },
    "observation_sources": ["scan"],
    "scan": {
        "type": "scan",
        "topic": "scan",
        "min_height": 0.15,
        "max_height": 2.0,
        "enabled": True,
    },
}

docking_server = {
    "controller_frequency": 50.0,
    "initial_perception_timeout": 5.0,
    "wait_charge_timeout": 5.0,
    "dock_approach_timeout": 30.0,
    "undock_linear_tolerance": 0.05,
    "undock_angular_tolerance": 0.1,
    "max_retries": 3,
    "base_frame": "base_link",
    "fixed_frame": "odom",
    "dock_backwards": False,
    "dock_prestaging_tolerance": 0.5,
    "dock_plugins": ["simple_charging_dock"],
    "simple_charging_dock": {
        "plugin": "opennav_docking::SimpleChargingDock",
        "docking_threshold": 0.05,
        "staging_x_offset": -0.7,
        "use_external_detection_pose": True,
        "use_battery_status": False,
        "use_stall_detection": False,
        "external_detection_timeout": 1.0,
        "external_detection_translation_x": -0.18,
        "external_detection_translation_y": 0.0,
        "external_detection_rotation_roll": -1.57,
        "external_detection_rotation_pitch": -1.57,
        "external_detection_rotation_yaw": 0.0,
        "filter_coef": 0.1,
    },
    "controller": {
        "k_phi": 3.0,
        "k_delta": 2.0,
        "v_linear_min": 0.15,
        "v_linear_max": 0.15,
        "use_collision_detection": True,
        "costmap_topic": "local_costmap/costmap_raw",
        "footprint_topic": "local_costmap/published_footprint",
        "transform_tolerance": 0.1,
        "projection_time": 5.0,
        "simulation_step": 0.1,
        "dock_collision_threshold": 0.3,
    },
}

loopback_simulator = {
    "base_frame_id": "base_footprint",
    "odom_frame_id": "odom",
    "map_frame_id": "map",
    "scan_frame_id": "base_scan",
    "update_duration": 0.02,
    "scan_range_min": 0.05,
    "scan_range_max": 30.0,
    "scan_angle_min": -3.1415,
    "scan_angle_max": 3.1415,
    "scan_angle_increment": 0.02617,
    "scan_use_inf": True,
}

config = {
    "bt_navigator": {"ros__parameters": bt_navigator},
    "planner_server": {"ros__parameters": planner_server},
    "controller_server": {"ros__parameters": controller_server},
    "velocity_smoother": {"ros__parameters": velocity_smoother},
    "local_costmap": {"local_costmap": {"ros__parameters": local_costmap}},
    "global_costmap": {"global_costmap": {"ros__parameters": global_costmap}},
    "map_saver": {"ros__parameters": map_saver},
    "smoother_server": {"ros__parameters": smoother_server},
    "behavior_server": {"ros__parameters": behavior_server},
    "waypoint_follower": {"ros__parameters": waypoint_follower},
    "collision_monitor": {"ros__parameters": collision_monitor},
    "docking_server": {"ros__parameters": docking_server},
    "loopback_simulator": {"ros__parameters": loopback_simulator},
}

path = join(dirname(__file__), "config/nav2.yaml")

with open(path, "w") as file:
    yaml.safe_dump(config, file)

print("generated nav2 config at", path)
