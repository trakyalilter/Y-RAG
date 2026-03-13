# Robokart Architecture

Robokart is developed as a .NET desktop application using WPF (Windows Presentation Foundation) for its user interface and a multi-layered business logic structure.

## Technical Details
- **Stack**: .NET, C#, WPF
- **Architecture**:
    - `RoboKart.Entity`: Data models and entity definitions.
    - `RoboKart.Dal`: Data Access Layer (likely SQL or similar).
    - `RoboKart.Bll`: Business Logic Layer containing application rules.
    - `RoboKart.Com`: Communication modules for cart/network interaction.
- **Database**: Integrated data storage for cart history and missions.
