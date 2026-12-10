# Testing

## Running them

`scripts/test.sh` (all), with a group or a single test as arguments; its header gives the forms.
The full log is `build/test.log`.

## Kinds of test

## What each area's tests cover

## Opt-in tests

<!-- Slow or visual suites that run only when asked (an environment variable), and what each is
for. -->


## Removed with the owner's OK

Tests removed, and files given a new skip or expected-failure marker, with the owner's agreement.
`scripts/check-tests.py` lets exactly these through. One line each, e.g.
"- `oldExportTest`: replaced by `exportRoundTrip` (owner, 2026-12-10)".
