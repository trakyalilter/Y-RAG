# Contouring Handshake Protocol

The communication with FANUC robots relies on specific OPC UA registers.

## Register Map
- **R122/R123**: Input registers from Robot to App (Triggers).
- **R101**: Output register from App to Robot (Inspection Results Bitmask).
- **R189**: Tool Length selector (`BBT40` vs `BBT50`).
- **R193**: Handshake status (1=Success, -1=Error).

## Bitwise Trigger Protocol (R122/R123)
Each camera uses **2 bits**:
- **Bit 0**: Active (1=Yes).
- **Bit 1**: Mode (0=Reference, 1=Instance).

## Result Masking (R101)
- **Status 1**: Pass (Success).
- **Status 0**: Fail.
- For `BBT40`, there are 4 zones per camera. For `BBT50`, there are 3 zones.
