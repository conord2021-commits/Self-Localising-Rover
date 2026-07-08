# Self-Localising Rover

A robotics project demonstrating autonomous rover localisation using particle filtering, sensor fusion, and path planning. The system estimates the rover's position within a known environment using data from onboard sensors and external landmarks.

## Overview

This repository implements a self-localising mobile robot capable of estimating its position while navigating an environment. The project combines localisation algorithms, robot control, communication protocols, and embedded software to provide a complete autonomous navigation prototype.

## Features

* Particle filter localisation
* Autonomous path planning
* Real-time robot control
* UDP communication between devices
* Arduino firmware for sensor integration
* Modular Python architecture

## Repository Structure

```text
Self-Localising-Rover/
├── Arduino/
├── Python/
├── Maps/
├── Images/
├── Documentation/
└── README.md
```

## Requirements

* Python 3.x
* NumPy
* OpenCV
* PySerial
* Arduino IDE
* Makeblock libraries (where applicable)

## Usage

1. Upload the Arduino firmware to the rover.
2. Connect the robot to the host computer.
3. Launch the Python localisation software.
4. Observe the estimated rover position and navigation behaviour in real time.

## Future Improvements

* SLAM implementation
* Improved obstacle avoidance
* ROS 2 integration
* Enhanced localisation accuracy
* Multi-sensor fusion using IMU and LiDAR

## License

This project is released under the MIT License.

## Author

Developed by **Conor Daly**.
