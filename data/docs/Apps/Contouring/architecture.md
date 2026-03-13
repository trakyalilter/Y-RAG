# Contouring Architecture

Contouring is a Python-based application optimized for high-speed industrial image processing.

## Tech Stack
- **Language**: Python
- **Communications**: OPC UA for Robot/PLC integration.
- **Image Processing**: Threaded execution to handle multiple cameras without blocking.

## Core Logic Flow
1. **Trigger Phase**: `CommunicateWithRobot.py` detects a value change in trigger registers.
2. **ACK Phase**: The App writes `0` back to the trigger register to acknowledge.
3. **Processing Phase**: `ImageProcessor.py` captures images and calls `DetectionManager.py`.
4. **Feedback Phase**: Final results are bit-masked and written back to `R101`.
