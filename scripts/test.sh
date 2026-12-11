#!/bin/sh
# Build and run the project's tests, printing only a short summary.
#
# Placeholder: /start-project (step 0) replaces this with the real wrapper. The real one:
#   scripts/test.sh                 all tests
#   scripts/test.sh <group>         one group
#   scripts/test.sh <group>/<test>  one test
# keeps the full log in build/test.log, prints a short summary, guards against the traps of
# running the tool by hand (listed here once known), and exits 0 only when every test passed.
# A full run also ends with its total time and its slowest groups, and warns (doesn't fail) above
# the project's time budget (docs/howto.md, "Tests still lean"). Where the tool allows, the tests
# build into their own folder, so an app build with other settings doesn't force a rebuild.
#
# Pass marker (every real test.sh keeps this): a full run (no arguments) deletes
# build/tests-passed first, and after every test passed on a checkout with no uncommitted changes
# writes the commit hash there. scripts/guard.py refuses a push to main without it. The lines
# that do it are marked "pass marker" below; copy them into the real wrapper.
#
# Run time (every real test.sh keeps this too): the same passing full run appends
# "<commit> <seconds>" to build/test-times.log. scripts/check-tests.py reads it to report a
# step's test cost (tests added and gone, full-run time before and after). Marked "run time".
#
# Until step 0 (while TEMPLATE.md exists) this runs the template's own tests, tests/template/:
#   scripts/test.sh                                  all of them
#   scripts/test.sh guard_test.GuardTest.test_no_verify   one file, class or test

cd "$(dirname "$0")/.." || exit 1
mkdir -p build
[ $# -eq 0 ] && rm -f build/tests-passed                          # pass marker
started=$(date +%s)                                                # run time

if [ ! -f TEMPLATE.md ]; then
    echo "scripts/test.sh is not set up yet: run /start-project." >&2
    exit 1
fi

if [ $# -eq 0 ]; then
    python3 -m unittest discover -s tests/template -p '*_test.py' > build/test.log 2>&1
else
    (cd tests/template && python3 -m unittest "$@") > build/test.log 2>&1
fi
status=$?
tail -n 3 build/test.log | grep -E '^(Ran|OK|FAILED)'
[ $status -ne 0 ] && echo "Full log: build/test.log"

if [ $status -eq 0 ] && [ $# -eq 0 ] && git diff --quiet HEAD; then   # pass marker
    git rev-parse HEAD > build/tests-passed                             # pass marker
    echo "$(git rev-parse HEAD) $(( $(date +%s) - started ))" >> build/test-times.log  # run time
fi                                                                      # pass marker
exit $status
