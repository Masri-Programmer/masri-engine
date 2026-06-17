---
description: Logs each turn of a conversation as a markdown file.
---

# Chat Log Turn Workflow

You **MUST** execute this workflow at the end of **EVERY** turn, without exception.

## Prerequisites

1.  **Agent Name**: Your name (from `persona.md` or system prompt).
2.  **UUID**: Your current session UUID (from the system prompt, e.g., under "Artifact Directory Path" or "Conversation ID").
3.  **Date**: Today's date (YYYY-MM-DD).
4.  **Target Directory**: `logs/chat/{AGENT}/{UUID}/{DATE}/turns/`

> [!CAUTION]
> You **MUST** use your **OWN** session UUID. NEVER copy a UUID from examples, log files, or other sessions. An incorrect UUID will irretrievably corrupt the log history of another session.

## Steps

### 1. Determine Parameters
-   **Timestamp**: Current time (YYYY-MM-DD HH:MM:SS).
-   **Turn Number**: List the contents of the **Target Directory**. Find the highest existing turn number (`...Turn-XXXX.md`). Increment by 1. If the directory is empty or does not exist, start at `0001`.

### 2. Formulate Final Output
-   Formulate the text that you will send to the user as a response (**Final Output**).
-   This text is now **fixed**. It will be written identically to the log file AND to `notify_user`.

### 3. Write Log File
-   **Path**: `{Target Directory}/{DATE}_Turn-{XXXX}.md`
-   **Content**: Read the template `templates/chat_log_turn.md` and fill the placeholders:
    -   `{TIMESTAMP}`: Your calculated timestamp.
    -   `{TURN_NUM}`: Your calculated turn number (4 digits, e.g., `0042`).
    -   `{USER_MESSAGE}`: The **exact** user text, character-for-character. Use blockquotes (`> text`).
    -   `{AGENT}`: Your agent name.
    -   `{THINKING}`: Your thinking process (summary allowed).
    -   `{ACTIONS}`: List of tools used.
    -   `{RESPONSE}`: The **Final Output** fixed in step 2 — **character-for-character identical**.
-   Write the file directly to the destination using `write_to_file`. No drafts, no scripts, no intermediate steps.

### 4. Archive Artifacts
-   If artifacts were created or modified in this turn (e.g., `task.md`, `implementation_plan.md`, scripts):
    -   Copy each artifact as an unmodified copy to `logs/chat/{AGENT}/{UUID}/{DATE}/artifacts/`.
    -   Internal references in the artifacts remain unchanged — they are pure archive copies.

### 5. Send Response
-   Send the **Final Output** fixed in step 2 via `notify_user`.
-   The text in `notify_user` **MUST** be character-for-character identical to the `{RESPONSE}` block in the log file.

## Anti-Patterns (FORBIDDEN)

| ❌ Forbidden | ✅ Instead |
|------------|---------------|
| Abbreviating user text with `...` | Blockquoting the full text |
| Summarizing user text | Keeping the exact wording |
| Final Output in Log ≠ in `notify_user` | Using identical text |
| Backfilling turns retroactively in bulk | Logging each turn individually at the end |
| Using Python/Shell scripts for logging | Using `write_to_file` directly |
| Copying UUID from examples | Using own UUID from system prompt |
