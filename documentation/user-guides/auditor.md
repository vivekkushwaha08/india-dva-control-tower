# Auditor portal guide

1. Enter the manufacturer organisation ID provided for the assigned audit engagement.
2. Load the calculation review queue.
3. Open a calculation run and inspect product/revision details, input provenance snapshot and analytical output snapshot.
4. Review each exception, its severity and resolution status. Trace declaration and evidence IDs in the input snapshot to source records.
5. Record a decision: approved, conditional or rejected. Provide reviewer identity, comments and structured findings.
6. Approval is blocked if any run-level exception remains open. A decision is final for that calculation run; a re-review requires a new calculation run.

The current portal is a development workflow, not an authenticated auditor workbench. Organisation ID is manually supplied; role claims, assigned-case controls and tamper-evident audit storage remain required for production.
