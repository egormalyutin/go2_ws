dir="$(dirname "$0")/.."

source /opt/ros/jazzy/setup.zsh
export RMW_IMPLEMENTATION=rmw_zenoh_cpp

if [ -e "$dir/install/setup.zsh" ]; then
    source "$dir/install/setup.zsh"
fi

if [ -e .venv/bin/activate ]; then
    source .venv/bin/activate
fi