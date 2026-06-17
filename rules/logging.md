# Chat Logging Protocol

## Requirements
1.  **Every turn is logged.** Run `.agent/workflows/log_chat_turn.md` at the end of **every** turn. No exceptions.
2.  **Verbatim.** User input is captured character-for-character. No `...`, no summary, no omission.
3.  **Final Output = Log.** The text in `notify_user` MUST be identical to the `{RESPONSE}` block in the log.
4.  **Timing.** Write the log BEFORE `notify_user`. However: formulate the final output text FIRST, THEN use it identically in the log AND `notify_user`.
5.  **No Bulk Logging.** Missing turns must be backfilled INDIVIDUALLY, not in blocks. Turns must NOT be fabricated.
