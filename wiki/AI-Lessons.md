# AI Lessons Learned — Customer Invites

This page captures what I learned while building, modernizing, and testing **customer_invites** with AI coding tools.

## Key Takeaways

- Cleaning up legacy repo hygiene (removing a committed `venv/` and tightening `.gitignore`) was the highest-leverage first step before modernizing the CLI.
- Using AI to add unit tests around boundary distances, malformed JSON lines, and coordinate validation turned a one-off script into a reliable CLI.
- Keeping the haversine calculation pure and dependency-free made verification straightforward.

## Workflow Notes

- I keep verification automated (unit tests, linters, or offline checks) so AI-assisted changes are validated objectively rather than by eye.
- I review security-sensitive paths—credentials, proxy headers, serialization, and file I/O—explicitly before publishing a repository.
