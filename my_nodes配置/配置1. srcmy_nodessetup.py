from setuptools import find_packages, setup

package_name = 'my_nodes'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='fxx',
    maintainer_email='fxx@todo.todo',
    description='ROS2 Task 1/2 nodes',
    license='Apache-2.0',
    entry_points={
        'console_scripts': [
            'publisher = my_nodes.publisher:main',
            'subscriber = my_nodes.subscriber:main',
            'count_server = my_nodes.count_server:main',
            'count_client = my_nodes.count_client:main',
        ],
    },
)