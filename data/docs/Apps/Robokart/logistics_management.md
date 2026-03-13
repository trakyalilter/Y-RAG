# Robokart: Logistics & Fleet Management

Robokart manages automated carts (AGVs/AMRs) and provides a centralized mission dispatching system.

## Mission Lifecycle (`MainTaskManager.cs`)
Missions are handled as complex tasks composed of multiple sub-tasks.

### State Transitions
1. **Idle**: Cart is standing by for an assignment.
2. **Assigned**: Mission dispatched via MQTT.
3. **In-Progress**: Cart navigating between "Goals" (defined in `GoalManager.cs`).
4. **Finished**: Mission completion reported back to the Fleet Manager.

## Communication Infrastructure
The app utilizes a dual-path communication system:
- **MQTT (MQTTnet)**: Primary control channel for real-time mission updates and heartbeat.
    - `AmrMqttManager.cs`: Handles subscription to robot topics.
- **OPC UA**: Used for integrating with stationary factory equipment (PLCs, charging stations).
    - `Opc.Ua.Core` dependency for Equipment Handshaking.

## Operational Support
- **Error Handlers**: `ErrorMessageService.cs` maps robot-reported numerical errors to human-readable strings.
- **Simulation Mode**: Controlled via `MyLocalization.en.resx`, allowing a simulation delay for testing mission logic without physical robots.
- **Pallet Calculation**: `PalletCalculator.cs` determines optimal loading patterns for AGVs based on box dimensions and cart capacity.
