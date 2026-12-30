# Branch engine

Use `master` for Strata or `sync-strata` for Sync-Strata. A checkout has exactly one engine entry and one
set of supported builds. The configurator and runner use that engine automatically. The engine field in
a recipe or saved run identifies the engine and must agree with the checkout. Use separate working
directories if keeping local plans and bench.json for both branches.

Keep `track` at `exact` for comparable results. Other tracks are separate. The Sync-Strata branch
supports plain Tiers 1, 3 and 4a up to 256K. Its exact track uses R10. Check the resolved configuration,
the engine version and the model packs before starting. Follow setup.md and run.md for approvals.
