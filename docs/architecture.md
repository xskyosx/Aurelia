# UG-013 software architecture v0.1

## Data flow
Synthetic signal generator → timestamp observer → coincidence report → experiment record.

The CPU demo is a separate educational instruction-execution model. The three named roles are software responsibilities coordinated in one Python process, not three independent processors.

## Roles
- LUNA: validate and accept incoming data.
- ADA: verify constraints, program structure and measurement configuration.
- AURORA: calculate summaries and execute virtual instructions.

## Design principles
1. Preserve raw inputs before transformations.
2. Store configuration, random seed and model version with every result.
3. Separate measured, assumed, simulated and interpreted values.
4. Fail loudly on invalid inputs.
5. Never promote a hypothesis to established fact without evidence.
