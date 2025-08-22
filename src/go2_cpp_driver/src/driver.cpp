#include <chrono>
#include <memory>
#include <string>

#include "geometry_msgs/msg/transform_stamped.hpp"
#include "geometry_msgs/msg/twist.hpp"
#include "nav_msgs/msg/odometry.hpp"
#include "rclcpp/rclcpp.hpp"
#include "sensor_msgs/msg/joint_state.hpp"

#include <unitree/idl/go2/LowState_.hpp>
#include <unitree/idl/ros2/Odometry_.hpp>
#include <unitree/robot/channel/channel_subscriber.hpp>

#include <unitree/robot/go2/sport/sport_client.hpp>

#include <tf2_ros/transform_broadcaster.h>

using namespace unitree::common;
using namespace unitree::robot;

using namespace std::chrono_literals;

using geometry_msgs::msg::TransformStamped;
using geometry_msgs::msg::Twist;
using nav_msgs::msg::Odometry;
using sensor_msgs::msg::JointState;

using nav_msgs::msg::dds_::Odometry_;
using unitree_go::msg::dds_::LowState_;

using namespace std::placeholders;

template <typename T> struct UtSub {
    UtSub() {
    }

    template <typename C> void set(const std::string &name, C cb) {
        sub.reset(new ChannelSubscriber<T>(name));
        sub->InitChannel([cb = std::move(cb)](const void *_msg) {
            auto msg = static_cast<const T *>(_msg);
            cb(*msg);
        });
    }

  private:
    ChannelSubscriberPtr<T> sub;
};

struct Driver : public rclcpp::Node {
  public:
    Driver() : Node("cpp_drivers"), tf_broadcaster(*this) {
        sport_client.SetTimeout(10.0f);
        sport_client.Init();

        joint_pub = create_publisher<JointState>("joint_states", 10);
        odom_pub = create_publisher<Odometry>("odom", 10);

        low_state_sub.set("rt/lowstate",
                          std::bind(&Driver::low_state_handler, this, _1));

        odom_sub.set("rt/utlidar/robot_odom",
                     std::bind(&Driver::odom_handler, this, _1));

        cmd_vel_sub = create_subscription<Twist>(
            "cmd_vel", 1, std::bind(&Driver::cmd_vel_handler, this, _1));
    }

  private:
    void odom_handler(const Odometry_ &msg) {
        // odom
        nav_msgs::msg::Odometry o;

        o.header.stamp = now();
        o.header.frame_id = "odom";
        o.child_frame_id = "base_link";

        o.pose.pose.position.x = msg.pose().pose().position().x();
        o.pose.pose.position.y = msg.pose().pose().position().y();
        // o.pose.pose.position.z = msg.pose().pose().position().z() +
        // 0.07;
        o.pose.pose.position.z = msg.pose().pose().position().z();

        o.pose.covariance.fill(0.);

        o.pose.pose.orientation.x = msg.pose().pose().orientation().x();
        o.pose.pose.orientation.y = msg.pose().pose().orientation().y();
        o.pose.pose.orientation.z = msg.pose().pose().orientation().z();
        o.pose.pose.orientation.w = msg.pose().pose().orientation().w();

        o.twist.twist.linear.x = msg.twist().twist().linear().x();
        o.twist.twist.linear.y = msg.twist().twist().linear().y();
        o.twist.twist.linear.z = msg.twist().twist().linear().z();

        o.twist.twist.angular.x = msg.twist().twist().angular().x();
        o.twist.twist.angular.y = msg.twist().twist().angular().y();
        o.twist.twist.angular.z = msg.twist().twist().angular().z();

        o.twist.covariance.fill(0.);

        odom_pub->publish(o);

        // tf
        geometry_msgs::msg::TransformStamped t;

        t.header.stamp = now();

        t.header.frame_id = "odom";
        t.child_frame_id = "base_link";

        t.transform.translation.x = msg.pose().pose().position().x();
        t.transform.translation.y = msg.pose().pose().position().y();
        // t.transform.translation.z = msg.pose().pose().position().z() +
        // 0.07;
        t.transform.translation.z = msg.pose().pose().position().z();

        t.transform.rotation.x = msg.pose().pose().orientation().x();
        t.transform.rotation.y = msg.pose().pose().orientation().y();
        t.transform.rotation.z = msg.pose().pose().orientation().z();
        t.transform.rotation.w = msg.pose().pose().orientation().w();

        tf_broadcaster.sendTransform(t);
    }

    void low_state_handler(const LowState_ &msg) {
        JointState j;

        j.header.stamp = now();

        j.name = {
            "FL_hip_joint", "FL_thigh_joint", "FL_calf_joint",
            "FR_hip_joint", "FR_thigh_joint", "FR_calf_joint",
            "RL_hip_joint", "RL_thigh_joint", "RL_calf_joint",
            "RR_hip_joint", "RR_thigh_joint", "RR_calf_joint",
        };

        auto &ms = msg.motor_state();
        j.position = {
            ms[3].q(), ms[4].q(),  ms[5].q(),  ms[0].q(), ms[1].q(), ms[2].q(),
            ms[9].q(), ms[10].q(), ms[11].q(), ms[6].q(), ms[7].q(), ms[8].q(),
        };

        joint_pub->publish(j);
    }

    void cmd_vel_handler(const Twist::SharedPtr msg) {
        sport_client.Move(msg->linear.x, msg->linear.y, msg->angular.z);
    }

    UtSub<LowState_> low_state_sub;
    UtSub<nav_msgs::msg::dds_::Odometry_> odom_sub;

    tf2_ros::TransformBroadcaster tf_broadcaster;
    rclcpp::Publisher<Odometry>::SharedPtr odom_pub;
    rclcpp::Publisher<JointState>::SharedPtr joint_pub;

    rclcpp::Subscription<Twist>::SharedPtr cmd_vel_sub;

    go2::SportClient sport_client;
};

int main(int argc, char *argv[]) {
    ChannelFactory::Instance()->Init(0, "eth0");

    rclcpp::init(argc, argv);
    rclcpp::spin(std::make_shared<Driver>());
    rclcpp::shutdown();

    return 0;
}