# ILoader Architecture & Workflows

## Architecture
- **Framework**: .NET / WPF
- **Logic Components**:
    - `ILoader.MachineCommunicate`: Core module for Focas and machine protocols.
    - `ILoader.Guidance`: Logic for guiding parts into position.
    - `syslibrary`: Common utilities and shared logic.

## Focas Connection Workflow
- Each machine is configured with a dedicated Focas connection.
- The system supports "multi-machine" mode where connections are managed independently.

## Macro Value Management
- Macro values are stored in the system and sent to the machine based on the selected "macro set".
- Updates from V1.0 to V3.x require resetting the macro table and re-entering values in settings.
