# DummyDataGenerator PoC — Design

## Context

This is stage 4 of the 5-stage S-Semi curriculum
(ConsoleMVC → DataPersistence → DataMonitor → DummyDataGenerator →
SampleOrderSystem) building toward `SampleOrderSystem`, a console-based
sample ("시료") order/production management program (see workspace
`description.md` for the full domain). Stage 2 (`DataPersistence`) built a
generic `JsonRepository` with a `max(existing ids, default=0) + 1`
sequential-id scheme. `DummyDataGenerator` is a separate git repo with no
code sharing from `DataPersistence`, so it re-implements a small, write-only
JSON store reproducing that same id scheme, so the dummy data it produces is
structurally compatible with what `DataPersistence`/`SampleOrderSystem`
expect. It's an interactive, menu-driven console tool (same style as
`ConsoleMVC`), not a one-shot script.

## Scope

**In scope:** an interactive menu (시료 더미 생성 / 주문 더미 생성 / 종료)
that generates N random `Sample` or `Order` records with realistic domain
fields and appends them to `data/samples.json` / `data/orders.json` using a
max+1 id scheme identical to `JsonRepository`'s. Order generation references
an existing sample id at random, drawn from what's already in
`data/samples.json`.

**Out of scope:** reading/editing/deleting existing records (write-only,
append-only tool), full CRUD, a one-shot CLI-args mode (explicitly rejected
in favor of the interactive menu), generating orders when no samples exist
yet (blocked with a message instead), realistic referential integrity beyond
picking an existing sample id (e.g., no stock/qty consistency checks between
the two collections).

## Package Structure

```
DummyDataGenerator-yulgon-09013121/
  main.py
  generator/
    __init__.py
    repository.py     # JsonStore: list_all(), create(data) — append-only, max+1 id, mirrors JsonRepository's id scheme
    factory.py         # make_sample(), make_order(sample_id) — random domain data generation
    console.py         # ConsoleView + GeneratorConsole menu loop
```

`data/` is this repo's own subdirectory (PoC independent testing, same
convention as `DataPersistence`/`DataMonitor`). `SampleOrderSystem` wires
this generator to the real data path in stage 5.

## Menu Flow

```
Main: 1. 시료 더미 생성   2. 주문 더미 생성   3. 종료

1 -> prompt for a count -> call make_sample() that many times -> each
     appended via the samples JsonStore's create()
2 -> read existing sample ids from data/samples.json
     - if empty: show "먼저 시료를 생성하세요" and return to main menu
     - otherwise: prompt for a count -> for each, pick a random existing
       sample id -> make_order(sample_id) -> appended via the orders
       JsonStore's create()
```

## Dummy Data Rules

- **Sample:** `name` (random choice from a fixed name pool), `avg_production_time`
  (random float in [1.0, 5.0], 1 decimal place), `yield_rate` (random float in
  [0.7, 1.0], 2 decimal places), `stock` (random int in [0, 100]).
- **Order:** `sample_id` (random choice among existing sample ids),
  `customer` (random choice from a fixed name pool), `qty` (random int in
  [1, 20]), `status` always `"RESERVED"` (a freshly generated order is
  always newly reserved, matching `description.md`'s order lifecycle).

## Error Handling

A non-numeric or non-positive count input shows "잘못된 입력입니다." and
returns to the main menu (no retry loop — the user just re-selects the menu
option if they want to try again). Attempting to generate orders with zero
existing samples shows a guidance message and returns to the main menu
without creating anything.

## Testing

`repository.py` is tested like `DataPersistence`'s `JsonRepository`, using
`tmp_path` for real file I/O (create assigns/persists the right id,
list_all reflects what's stored). `factory.py`'s random generators are
tested structurally — asserting generated values fall within their declared
name pools / numeric ranges, not exact values (since output is
non-deterministic by design). `console.py`'s menu flow is tested with a
`FakeView` (same pattern as `ConsoleMVC`/`DataMonitor`): count prompts,
the "no samples yet" guidance path, and that the right number of records
actually landed in the backing `JsonStore`.

## Process Note

Implementation proceeds step-by-step; each step ends with its own git
commit, in English (same convention as the prior three stages).
