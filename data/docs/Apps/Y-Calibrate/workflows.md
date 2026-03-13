# Y-Calibrate Workflows

## Camera Calibration Workflow
1. **Setup**: Position ChArUco board clearly in view.
2. **Snapshot**: Capture 8-15 images from various angles and distances.
3. **Internal Calibration**: The system computes the camera matrix and lens distortion.
4. **Validation**: Check reprojection error (target < 0.5 pixels).

## Hand-Eye Calibration Workflow
1. **Robot Connection**: Connect to the robot via OPC UA (default port 4880).
2. **Synced Capture**: Record 13-20 pairs of (Image + Robot Pose).
3. **Find Camera Position**: Solve the AX=XB equation to find the camera-to-gripper transformation.
4. **Export**: Results are saved as `.npy` files in the `Matrices/` directory.
