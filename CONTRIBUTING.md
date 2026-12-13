[Handbook](README.md) / Contributing

# Keep the handbook reproducible

Use a pull request. Link the implementation or run that supports each changed instruction. Tell the reader where to run a command and whether it writes, dispatches, deploys or publishes. Prefer one public example per concept. Keep dated observations distinct from intended policy.

1. Edit the shortest guide that owns the procedure. Add a link from the index if needed.
2. Run `python3 -B checks/handbook.py` from this repository with Python 3.11+. It checks navigation, local links, fenced JSON and Bash syntax. It never runs shell examples from prose.
3. For the integration check, prepare the three [lab checkouts](guides/setup.md) and run `python3 -B checks/handbook.py --lab /absolute/path/to/getpatched-lab`. Use only the trusted pinned repositories. CI checks the same example on Ubuntu using read-only checkout permissions.
4. When updating a pin, check the package caller, shared workflow, Platform checkout, example results and links together. Keep the CI fixture independent of floating branches. The handbook checks do not build packages or prove live availability.
5. Request an independent review. Resolve findings, rerun checks and merge through the protected branch.

Use [community requests](https://getpatched.dev/requests) for package work. Follow [private disclosure](SECURITY.md) for security reports. Original documentation is covered by the [MIT license](LICENSE). Linked packages and patches keep their own terms.
