# Instantiated Tasks

Task instances created by `scripts/new_task.py <TASK-ID> --project .` land
here as `<TASK-ID>.yaml` files containing the mandatory 14-field schema.

Rules:

- Fill every `<FILL: ...>` marker before claiming the task; a task instance
  missing a field is not executable.
- Keep the registry-metadata comment block at the bottom unchanged.
- Do not commit task files containing secrets or Restricted data.
- When a task reaches VERIFIED/DONE, the evidence reference lives in
  `STATE.md` and `EVIDENCE/`; this file is the execution record.
