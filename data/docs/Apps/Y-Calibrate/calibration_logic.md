# Y-Calibrate: Hand-Eye Calibration Logic

This document details the mathematical and logical implementation of the Hand-Eye calibration process in Y-Calibrate.

## Calibration Algorithms (`calibration.py`)
The system implements several AX=XB solvers using the OpenCV `calibrateHandEye` module.

| Method | Enum Value | Reference |
| :--- | :--- | :--- |
| **TSAI** | 0 | Tsai, Lenz: A New Technique for Fully Autonomous and Efficient 3D Robotics Hand/Eye Calibration |
| **PARK** | 1 | Park, Martin: Robot Sensor Calibration: Solving AX = XB on the Euclidean Group |
| **HORAUD** | 2 | Horaud, Dornaika: Hand-eye Calibration |
| **ANDREFF** | 3 | Andreff et al: On-line Hand-Eye Calibration |
| **DANIILIDIS** | 4 | Daniilidis: Hand-Eye Calibration Using Dual Quaternions |

### T2Base Calculation
The core goal is to determine the transformation matrix $X$.
- **Formula**: $A \cdot X = X \cdot B$
- **A**: Robot gripper movement relative to the robot base.
- **B**: Camera movement relative to the calibration board (detected markers).
- **X**: Found transformation (Camera to Gripper or Camera to Base).

## Coordinate Transformations (`transformation_calculator.py`)
- **Robot Pose**: Handled as (X, Y, Z, W, P, R). 
    - (X,Y,Z) in millimeters.
    - (W,P,R) as Euler angles in degrees (Fanuc conventional).
- **Matrix Files**: Saved as `.npy` files in the `Matrices/` directory of the station.
    - `GRIPPER_TO_WORLD.npy`: Extracted from PR[205].
    - `USERFRAME_TO_WORLD_YTMC.npy`: Extracted from PR[207].
