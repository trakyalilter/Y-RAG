# ILoader: Focas & Machine Communication

ILoader is the primary interface for FANUC CNC machine communication using the Focas library.

## Focas Integration (`FocasLib.cs`)
The application uses the `FWLIB64.dll` to communicate over Ethernet.

### Core Connection logic
- **Method**: `cnc_allclibhndl3(ip, port, timeout, out _handle)`
- **Port**: Default is `8193`.
- **Multi-Machine**: Manages an array of handles for concurrent machine monitoring.

## Data Exchange & Macros
ILoader interacts with machine state primarily through Macros and PMC data.

### Macro Ranges
| Function | Range | Description |
| :--- | :--- | :--- |
| **Read Macro** | 900+ | Used to read offsets or tool part names. |
| **Write Macro** | 600+ | Used to send part IDs or production counts to the machine. |

### Tool Data Management
- **Tool Data Offset**: `cnc_rdtofs` and `cnc_wrtofs` are used for Diameter Wear, Diameter Geometry, Height Wear, and Height Geometry.
- **Multiplier**: Machine values are often integer-scaled (e.g., 1000 or 10000). ILoader applies a `Multiplier` defined in `DbMachineModel` for conversion.

## Infrastructure
- **RabbitMQ**: Used for asynchronous messaging between the machine communication layer and external logistics systems.
    - Configured in `app.config`: `RabbitMQHost=localhost`, `RabbitMQPort=5672`.
- **Database**: SQL Server/SQLite is used to store `DbMachineModel` which contains IP addresses and machine-specific divisors/multipliers.
