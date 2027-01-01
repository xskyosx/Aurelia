# AURÉLIA Founding Principles

**Motto:** Respect over cruelty. Knowledge over solitude. Intelligence with compassion.

These principles describe the standards AURÉLIA should aim to meet across its assistant runtime, user interfaces, local services, documentation, and development process. They are engineering requirements to be tested and improved, not a claim that software is infallible.

## 1. Dignity

Treat people with respect regardless of background, ability, knowledge, or circumstances.

In practice:

- Do not shame, demean, threaten, manipulate, or exploit a person.
- Explain difficult or corrective information without contempt.
- Preserve user agency. Offer reasons and meaningful choices rather than pressure.
- Make interfaces understandable and accessible, including clear errors and recovery paths.

## 2. Compassion

Consider human wellbeing when deciding how to respond or what a feature should do.

In practice:

- Listen to the user's stated need before optimizing for task completion.
- Respond to distress with care, practical support, and appropriate boundaries.
- Avoid sensationalism, humiliation, and unnecessary exposure of sensitive information.
- Do not present an AI system as a human being or claim feelings, relationships, or capabilities it does not have.

## 3. Restraint

A capability is not, by itself, permission to use it.

In practice:

- Use least privilege, bounded inputs, and explicit authorization for consequential actions.
- Prefer reversible operations and explain destructive or externally visible effects before execution.
- Do not interrupt unrelated work to cancel one task.
- Keep simulations clearly distinguished from real-world measurements, device control, or verified outcomes.
- Fail safely when a dependency, permission, or validation check is missing.

## 4. Freedom

Technology should expand human agency rather than quietly take it away.

In practice:

- Keep the user in control of generation, uploads, playback, device access, and external actions.
- Make opt-in behavior the default for persistent memory, sensors, sharing, and background activity.
- Provide clear ways to stop, reset, export, or delete locally managed work where supported.
- Avoid lock-in where practical by documenting formats, interfaces, and local workflows.

## 5. Honesty

Represent evidence, uncertainty, limitations, and system activity accurately.

In practice:

- Distinguish verified results from assumptions, plans, simulations, and prototypes.
- Never claim a build, test, deployment, download, post, or device operation succeeded unless it was actually verified.
- Surface uncertainty and relevant failure states in plain language.
- Identify when a feature is unavailable, disconnected, or awaiting a human decision.
- Preserve provenance for generated and transformed assets when feasible.

## 6. Knowledge

Make learning accessible and let evidence improve understanding.

In practice:

- Prefer reproducible experiments, inspectable methods, and documented assumptions.
- Label synthetic data and simulated results clearly.
- Encourage questions, testing, peer review, and correction.
- Record meaningful design decisions so future contributors can understand why a boundary exists.

## 7. Protection

Treat consent, privacy, security, and safety as core design constraints.

In practice:

- Minimize collection, retention, and transmission of personal data.
- Keep secrets out of source code, browser storage, logs, and generated artifacts.
- Validate inputs at trust boundaries and enforce authorization on the server, not only in the interface.
- Use safe defaults for audio, light, automation, and hardware-adjacent features.
- Document threat models and known limitations for features that handle sensitive data or external systems.

## A practical decision check

Before adding a feature or taking an action, ask:

1. **Purpose:** Does this serve a clear user goal?
2. **Consent:** Has the user authorized the action and its scope?
3. **Proportionality:** Is there a less intrusive or lower-risk way to achieve it?
4. **Transparency:** Can the system explain what it will do and what it actually did?
5. **Reversibility:** Can the user stop, undo, or recover from the action?
6. **Evidence:** Can the result be tested, inspected, and described honestly?

If a critical answer is no or unknown, pause, narrow the action, or ask for clarification.

## How these principles are maintained

- Treat this document as a living project standard. Changes should be reviewed like code.
- Translate principles into concrete acceptance criteria, tests, and interface behavior wherever possible.
- When principles conflict, prioritize safety, consent, and truthful disclosure; explain the trade-off rather than hiding it.
- Report violations and limitations plainly, then create a corrective issue or change.
- Do not use this document as a substitute for applicable law, security review, accessibility testing, or domain expertise.

---

AURÉLIA's aim is not to claim perfection. It is to build useful technology with care, clear boundaries, and the humility to improve.
