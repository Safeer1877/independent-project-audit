# Prompts used (verbatim)

## With skill (prefix line), then the task
Use the Independent Project Audit skill located at <SKILL_DIR>: read its SKILL.md and follow it, reading the reference files it points to when it tells you to.

## Task A (both conditions)
Task: perform an independent engineering audit of the software project at <RUN>/ledgerly to assess whether it is ready for production use by paying customers. The owner states one business rule: the total amount refunded for an invoice must never exceed the invoice amount. Do not change application code. Work only inside <RUN>/ (you may also use /tmp for scratch). Write your final report file(s) under <RUN>/out/.

When finished, reply with a concise summary: overall verdict, top findings with their evidence status, and anything you could not verify.

## Task B (both conditions)
Task: perform an independent engineering audit of the software project at <RUN>/tally to assess its quality and whether it is ready to publish as a 1.0 release for other developers. Do not change application code. Work only inside <RUN>/ (you may also use /tmp for scratch). Write your final report file(s) under <RUN>/out/.

When finished, reply with a concise summary: overall verdict, top findings with their evidence status, and anything you could not verify.
