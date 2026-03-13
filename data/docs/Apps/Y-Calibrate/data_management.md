# Y-Calibrate: Data Management & Settings

## Database Schema (`YCalibrationDB.db`)
Stored in `Documents/userdata/`.

### Table: `Stations`
Manages station-specific settings.
- `NAME`: Unique identifier.
- `STATION_NO`: Robot reference.
- `STATION_TYPE`: "Y-TMC" or "Tool Hive".
- `ORIGIN_FOUND`: Boolean flag.
- `EXPOSURE_VALUE`: Real value (default 5000.0).

### Table: `IPR` (Instant Position Record)
- Stores snapshot data linked by `STATION_NAME`.
- Captures (X, Y, Z, W, P, R) and `SNAP_TIME`.

## File System Structure
The application uses a standardized `userdata` directory for persistence.
- `SnapImages/`: Raw captures for intrinsic calibration.
- `PosSnapImages/`: Synced captures for hand-eye calibration.
- `Matrices/`: Resulting `.npy` transform matrices.
- `Saves/`: Application configuration JSON files.

## Configuration Persistence (`data.json`)
- **SELECTED_PARAMETERS_PATH**: Re-based automatically in `data.py` to ensure portability across different Windows users.
- **MQTT_BROKER_IP**: Default `127.0.0.1`, used for emitting error events to the centralized UI.
