from glob import glob

from setuptools import setup

package_name = 'ros2_control_python_capabilities_demo'

setup(
    name=package_name,
    version='0.1.0',
    packages=[package_name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Fraunhofer IPA',
    maintainer_email='ipa@fhg.de',
    description='Short Python examples for ros2_control',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'send_trajectory = ros2_control_python_capabilities_demo.send_trajectory:main',
            'safe_send_trajectory = ros2_control_python_capabilities_demo.safe_send_trajectory:main',
            'send_forward_command = ros2_control_python_capabilities_demo.send_forward_command:main',
        ],
    },
)
