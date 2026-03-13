# Contouring: Bitwise Handshake Protocol

Contouring operates as a high-speed vision server communicating with FANUC robots via the `CommunicateWithRobot.py` and `RobotController.py` modules.

## Trigger Registers (Robot -> App)
Registers **R122** and **R123** are used as input triggers.

### Trigger Bitmask Logic
Each camera (1-4) is assigned 2 bits in the trigger register.
- **R122**: Controls Camera 1 (Bits 0-1) and Camera 2 (Bits 2-3).
- **R123**: Controls Camera 3 (Bits 0-1) and Camera 4 (Bits 2-3).

| Bit Offset (Per Camera) | Meaning |
| :--- | :--- |
| **0** | **Capture Flag**: Set to 1 to request an inspection. |
| **1** | **Mode Flag**: 0 = Reference (Master) Capture, 1 = Instance (Inspection) Capture. |

**Example**: Sending `5` (binary `0101`) to **R122** triggers:
- Camera 1: Capture (Bit 0=1) in Instance mode (Bit 1=0). *Note: The code interprets Bit 1=0 as Reference if not handled carefully, verify against `RobotController.js` logic.*
- Camera 2: No action.

## Handshake Sequence
1. **Trigger**: Robot writes to **R122** or **R123**.
2. **Acknowledge (ACK)**: App immediately writes `0` back to the trigger register.
3. **Status Check**: App writes `100` to **R193** to indicate "Processing Started".
4. **Result**: App writes bitmasked results to **R101** and final success/error code to **R193**.
    - **R193 = 1**: Logic Success (Everything OK).
    - **R193 = -1**: Logic Error (Alignment or Detection failure).

## Config Switching
The app supports automatic configuration switching based on **R189** (Tool Length).
- **Value 40**: Switch to `BBT40` configuration.
- **Value 50**: Switch to `BBT50` configuration.
- This changes the active ROI zones and inspection parameters dynamically.
