"""Engineering workflow and tool selection for the PLE Antigravity adapter."""

SMALL_CATALOG_LIMIT = 24


def tool_settings(names: list[str]) -> dict[str, dict[str, bool]]:
    """Keep small catalogs visible and leave large catalogs searchable on demand."""
    eager = len(names) <= SMALL_CATALOG_LIMIT
    return {name: {"eager": eager} for name in names}


ENGINEERING_WORKFLOW = """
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
