# Development instructions

- Follow the existing modular architecture and keep backend, frontend,
  machine-learning, data, and test responsibilities in their respective areas.
- Implement only the milestone explicitly requested. Do not add product
  features during project-initialization or documentation-only milestones.
- Explain important technical decisions and introduce new concepts clearly in
  the relevant documentation or change summary.
- Avoid unnecessary dependencies, abstractions, and overengineering.
- Never hardcode credentials, tokens, or other secrets. Use environment-based
  configuration and keep local secret files out of version control.
- Preserve reproducibility and provide automated tests for implemented
  behavior.
- Keep training and evaluation datasets independent; do not leak evaluation
  examples into training or tuning.
- Never fabricate performance metrics or imply that an unmeasured model has
  been evaluated.
- Clearly distinguish simulated/synthetic data from real data in storage,
  documentation, and any user-facing output.
- Never recommend recalled or potentially affected inventory for redistribution
  pending verification.
- Never automatically certify food as safe.
- After initialization, use feature branches and pull requests for changes.
- Do not commit, push, or create remote repositories without explicit
  permission.
