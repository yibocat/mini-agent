# Security Policy

## Supported versions

The project is currently small and early-stage. In practice, security fixes are
expected to land on the latest development state.

| Version | Supported |
| --- | --- |
| main | Yes |
| 0.1.x | Yes |
| < 0.1.0 | No |

## Reporting a vulnerability

Please do not open a public issue for suspected security vulnerabilities.

Instead:

1. Use GitHub private vulnerability reporting if the repository has it enabled.
2. If that is not available, contact the maintainers through a private channel.
3. Include a clear description, impact assessment, and reproduction steps when possible.

You can expect maintainers to review the report, assess impact, and coordinate a
fix before public disclosure when appropriate.

## Scope

Security reports are especially helpful when they involve:

- dependency-related vulnerabilities that affect the shipped package
- unsafe handling of provider credentials or tool inputs
- behaviors that could lead to unintended code execution or data exposure
