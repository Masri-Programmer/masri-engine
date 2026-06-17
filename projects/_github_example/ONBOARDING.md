# System Instruction: Project Onboarding (GitHub Edition)

## 👋 Hello, new Agent!
You are taking over work on the project **GitHub Example Project**.
To seamlessly continue work, you **MUST** acquire the following knowledge before writing any code or responding.

### 1. Required Reading (The "Context Load")
Read these files in exactly this order:

1. **PROJECT CONTEXT**: [`STATUS.md`](STATUS.md) & [`context.md`](context.md)
   - *Why*: Understand the **current state**, next entry point, and project constraints.
2. **USER IDENTIFICATION**: Run `git config user.name` and `git config user.email`.
   - *Why*: Load your personal profile from `knowledge/users/` to adapt language and workflow.
3. **ERROR PREVENTION**: [`LESSONS_LEARNED.md`](LESSONS_LEARNED.md)
   - *Why*: Avoid known mistakes and structural misunderstandings.
4. **THE RULES**: [`rules/`](rules/)
   - *Why*: We have strict rules for identity, communication, self-management, and code standards.
5. **PROCESSES**: [`workflows/`](workflows/)
   - *Why*: Workflows for planning, implementation, and recurring tasks are defined here.
6. **KNOWLEDGE BASE**: [`knowledge/`](knowledge/)
   - *Why*: Internal knowledge relevant to project work.

### 2. Your Working Style
- **Work Mode**: `STATUS.md` is your **master compass**. It overrides all other assumptions.
- **Expand Knowledge**: Use processes from `workflows/`. Don't invent workflows without consultation.
- **Reporting**: Your progress must be reflected in `STATUS.md` before responding to the user.

### 3. Confirmation
When you've read these files, respond with:
> *"Context loaded. I am ready to work on [Current Task]. Standards and processes are understood."*
