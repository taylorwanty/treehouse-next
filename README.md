# treehouse-next

New Treehouse pieces designed in the Dec 24, 2026 prototype, written while the Mac was offline.

- Everything here is **unmounted**: plain functions with tests, no routes, no file or network access, no real data.
- Written to match treehouse-dashboard as of Dec 18 (callbacks for `authorize` and readers, minimal dictionaries, `unittest`).
- Punch owns the real app. To use a piece: copy the file and its test into treehouse-dashboard, run the tests, then mount it behind the existing owner check. Nothing here has been run against 2.4.36 to 2.4.40.
- Work data only goes to Punch-side modules. Nothing here may be called from a Caesar route.

Run: `python3 -m unittest -v`
