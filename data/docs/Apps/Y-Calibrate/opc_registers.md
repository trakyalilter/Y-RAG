# Y-Calibrate: OPC UA Register Map (FANUC)

This document defines the specific registers used for synchronization between Y-Calibrate and the FANUC Robot Controller.

## Logic Registers (`data.py` & `robot_communicator.py`)

| Node/Register | Default ID | Variable Name | Purpose |
| :--- | :--- | :--- | :--- |
| **AMR Trigger** | R[117] | `AMR_ON_STATION_REG_NO` | Robot sets to 100 to trigger capture. App resets to 0. |
| **Station No** | R[151] | `STATION_NO_REG_NO` | Current active station ID for multi-station setups. |
| **Y-TMC Trigger** | R[152] | `Y_TMC_REG_NO` | 100=Calc required, 2=Read PR values. |
| **Counter** | R[200] | `IMAGE_COUNTER_REG_NO` | Current image index in the sequence (1 to max). |
| **Success Flag** | R[100] | `SUCCESS_REGISTER_NO` | 1=Success, 2=Failure. |
| **Error Code** | R[150] | `ERROR_CODE_REG_NO` | Specific error code when R[100]=2. |

## Position Registers (PR)
Positions are exchanged starting from a base SNPX address (default 6000).

- **PR[205]**: Gripper to World / AMR Frame to World.
- **PR[206]**: User Frame to World (Y-TMC).
- **PR[207]**: User Frame 1 to World (YTMC).
- **PR[208]**: User Frame to World (Tool Hive).
- **PR[88]**: Internal Y-TMC PR.

## Communication Settings
- **Endpoint**: `opc.tcp://{IP}:{PORT}/FANUC/NanoUaServer`
- **Namespace Index**: `ns=1;i=304` (Shared register block).
- **Reconnection Logic**: Implements exponential backoff (1.5s -> 3s -> 6s -> 12s -> 24s).
