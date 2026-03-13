# Y-Calibrate Architecture

The application is built using Python 3.11.5 and PyQt5 for the user interface. It focuses on modularity between camera interface, calibration logic, and robot communication.

## Technology Stack
- **Language**: Python 3.11.5
- **GUI Framework**: PyQt5
- **Computer Vision**: OpenCV (ArUco/ChArUco modules)
- **Communication**: OPC UA (via `asyncua` or similar)
- **Database**: SQLite for station and record management

## Core Modules
- `core/Calibration.py`: Mathematical implementation of Tsai, Park, Horaud, and other algorithms.
- `core/CommunicateWithRobot.py`: OPC UA client for real-time synchronization with FANUC robots.
- `camera/MVCAM.py`: Interface for Hikrobot industrial cameras.
- `ui/calUI.py`: Main window implementation using a custom dark professional theme.
