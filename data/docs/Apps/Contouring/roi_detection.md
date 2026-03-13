# Contouring: ROI & Detection Logic

Contouring handles complex inspections by dividing images into multiple Region of Interest (ROI) zones.

## ROI Management (`DetectionManager.py`)
Zones are defined in the application's configuration and mapped to the vision pipeline.

### Tool-Specific ROI Mapping
| Tool Type | Zone Count | Description |
| :--- | :--- | :--- |
| **BBT40** | 4 Zones | Optimized for shorter tool holders. Quadrant-based inspection. |
| **BBT50** | 3 Zones | Optimized for larger tool holders. Focused on critical taper surfaces. |

### Detection Types
- **Circle Detection**: Using `CirclesHandler` to find mounting points.
- **Rectangle Inspection**: Using `RectangleHandler` for edge checks.
- **Histogram Comparison**: Comparing the current instance ROI against a saved reference Master ROI.
    - Used to detect chipping, rust, or presence.
    - Result is based on a similarity threshold (Pass/Fail).

## Result Masking (R101 Output)
The bits in **R101** represent the Pass/Fail status of individual ROI zones.

- **Bits 0-3**: Results for Camera 1 zones.
- **Bits 4-7**: Results for Camera 2 zones.
- **Binary 1**: PASS (Zone is within tolerance).
- **Binary 0**: FAIL (Zone defective).

## Camera SDK Integration
- **SDK**: Hikrobot MVS SDK (`MVCAM.py`).
- **Resolution**: Fixed at 640x512 pixels for industrial processing.
- **Threading**: `Worker` thread in `ImageProcessor.py` manages the OPC UA loop to ensure UI responsiveness during high-speed robot cycles.
