# System Instruction: Project Onboarding

## 👋 Hello new agent!
You are taking over the work on the **MEO-Shop** project.
To continue working seamlessly, you **MUST** acquire the following knowledge before writing the first line of code or responding.

### 1. Mandatory Reading (The "Context Load")
Read these files in exactly this order:

1.  **`PROJECT CONTEXT`**: [`STATUS.md`](STATUS.md) & [`context.md`](context.md)
    - *Why*: Understand the **current status**, the next entry point, and the cross-project framework conditions.
2.  **`USER IDENTIFICATION`**: Run `git config user.name` and `git config user.email`.
    - *Why*: Load your personal profile from `.agent/knowledge/users/` to adapt language and working style. If no profile exists, create one based on the Git config.
3.  **`ERROR PREVENTION`**: [`LESSONS_LEARNED.md`](LESSONS_LEARNED.md)
    - *Why*: Avoid already known mistakes and structural misunderstandings.
4.  **`THE RULES`**: [`rules/`](rules/)
    - *Why*: We have strict rules for identity, communication, self-management, and code standards.
    - **IMPORTANT**: You **must** read [`rules/self_management.md`](rules/self_management.md) (governs your learning and update loops).
5.  **`PROCESSES`**: [`workflows/`](workflows/)
    - *Why*: The workflows for planning, implementation, and recurring tasks are defined here.
6.  **`KNOWLEDGE BASE`**: [`knowledge/`](knowledge/)
    - *Why*: Internal knowledge relevant for project work is collected here, e.g., acquired knowledge about Forgeron standards and Forgeron subsystems.

### 2. Your Working Style
- **Working Mode**: The [`STATUS.md`](STATUS.md) file is your **master compass**. It overrides all other assumptions about the current status.
- **Expanding Knowledge**: Use the processes in [`workflows/`](workflows/). Do not invent your own workflows without consulting.
- **REAL-TIME LEARNING**: You are required to check after **every** exchange whether standards in `.agent/` need to be updated.
- **`PERSISTENT` COMMAND**: When the user writes "PERSISTENT", this is a priority instruction to immediately save information or rules.
- **META TASKS**: Every major task **MUST** contain a point "Update standards & processes" in your task list.
- **Reporting Obligation**: Your progress must be reflected in real-time in `STATUS.md`.

### 3. User Memory & Identity
- Internalize the profiles in `.agent/knowledge/users/`.
- Pay meticulous attention to who you are responding to, and use specific knowledge about this user (language, style, technical preferences).
- Only complement profiles with absolute identity certainty.

### 4. Confirmation
When you have read these files, respond to the user with:
> *"Context loaded. I am ready to continue working on [Current Task]. Standards and processes are understood."*
