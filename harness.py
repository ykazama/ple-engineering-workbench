"""Engineering workflow and tool selection for the PLE Antigravity adapter."""

SMALL_CATALOG_LIMIT = 24


def tool_settings(names: list[str]) -> dict[str, dict[str, bool]]:
    """Keep small catalogs visible and leave large catalogs searchable on demand."""
    eager = len(names) <= SMALL_CATALOG_LIMIT
    return {name: {"eager": eager} for name in names}


ENGINEERING_WORKFLOW = """
Plan for up to 36 tool rounds and roughly 30,000 output tokens including tool
calls. Batch related reads and calculations. First identify the decision,
the complete list of deliverables and the primary sources. In the first few
rounds inspect the controlling instructions, dated correspondence and revisions
alongside the technical inputs. Where application tools exist, search the
relevant mailbox, records and shared files, including attachments. Preserve the
originals. Use the environment's application tools for required application
changes. If asked to draft, keep the response as a draft.

Use read_sources for targeted evidence across documents, inspect_workbook
for cell references and formulas, and Python for bulk calculations across
rows. When using bash, run code from /tmp to keep temporary scripts out of
the deliverables. If the project specifies a machine-readable contract,
follow the exact sheet order, columns, data types, identifiers, units,
rounding and archive paths. Prefer a single reproducible generation script
for multi-file packages when dependencies are present. Check the resulting
archive from disk. For drawing revisions, preserve the base drawing and
coordinate system, make the revisions on the requested sheet, and reconcile
quantities with the schedule and notes. A memo alone cannot replace a
requested drawing.

Start saving substantive work by round 8. Use the middle rounds for complete
coverage and the last few rounds to reconcile conflicts and audit outputs.
For a technical decision, make the final response useful on its own. Include
the recommendation, controlling source and revision, numerical calculation,
specific exceptions, and actionable follow-ups with owners and timing when
the evidence supports them. Respect any narrower requested response format.

For engineering work, identify the requested deliverables and controlling source
revisions. Record the page, sheet, range, or drawing callout behind each critical
input. Distinguish measurements, stated requirements, and assumptions. Check units,
coordinate frames and sign conventions at interfaces between files.

For design optimization, first construct a feasible baseline. Use executable
checks derived from the user's constraints. Write the first verified baseline immediately to the requested output.
Use mktemp -d under the remote /tmp for a private working copy. Preserve source
files except where the user explicitly requires in-place changes. Test revised
files in scratch, stage the checked file beside the destination, then atomically
rename it into place only if the hard checks still pass and the objective improves. Stop refining when two successive alternatives make no measurable gain.
Use quick bounds before expensive simulations. For review and memo tasks, spend
that effort tracing critical findings to source evidence.

Reopen the actual saved deliverables using an already installed independent reader where available.
Check representative values or geometry against a separate calculation and verify
the names, formats and locations requested. Repair concrete discrepancies; report
limitations explicitly. Keep working notes outside delivered folders.
Application tools may require discovery by name or description in large catalogs.
"""
