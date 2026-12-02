FROM ros:jazzy-ros-base

# Install dependencies before copying the rest of the source to keep this layer cached.
COPY package.xml /tmp/demo-deps/package.xml
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        iproute2 iputils-ping sudo terminator \
        gir1.2-keybinder-3.0 gir1.2-notify-0.7 librsvg2-common shared-mime-info \
        ros-jazzy-plotjuggler-ros ros-jazzy-rviz2 ros-jazzy-ur-robot-driver \
        ros-jazzy-rqt-joint-trajectory-controller \
        ros-jazzy-ros2-control ros-jazzy-ros2-controllers \
    && rosdep update --rosdistro jazzy \
    && rosdep install --from-paths /tmp/demo-deps --ignore-src --rosdistro jazzy -y \
    && rm -rf /var/lib/apt/lists/*

# Match the host user so files in the bind-mounted repository remain writable.
ARG USERNAME=ros
ARG USER_UID=1000
ARG USER_GID=1000
RUN if id -u ubuntu >/dev/null 2>&1; then userdel -r ubuntu; fi \
    && (getent group "$USER_GID" >/dev/null || groupadd --gid "$USER_GID" "$USERNAME") \
    && useradd --uid "$USER_UID" --gid "$USER_GID" --create-home --shell /bin/bash "$USERNAME" \
    && printf '%s ALL=(ALL) NOPASSWD: ALL\n' "$USERNAME" > /etc/sudoers.d/container-user \
    && chmod 0440 /etc/sudoers.d/container-user

WORKDIR /workspace
COPY --chown=${USER_UID}:${USER_GID} . src/ros2_control_python_capabilities_demo/
RUN chown "$USER_UID:$USER_GID" /workspace
USER ${USERNAME}

RUN mkdir -p "$HOME/.config/terminator" \
    && touch "$HOME/.config/terminator/config" \
    && /ros_entrypoint.sh colcon build --symlink-install --packages-select ros2_control_python_capabilities_demo \
    && printf '\n%s\n' \
        'source /opt/ros/jazzy/setup.bash' \
        'source /workspace/install/local_setup.bash' >> "$HOME/.bashrc"

CMD ["terminator", "--no-dbus"]
