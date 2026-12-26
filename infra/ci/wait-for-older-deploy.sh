#!/usr/bin/env bash
# The two production deploys (hetzner-deploy, ops-deploy) touch the same servers, so they must not run at the same time.
# They used to share one GitHub concurrency group, but a group keeps only one waiting run: a third one cancelled it,
# and a merged change silently never reached production. Now each has its own group, and the newer run waits here.
# Only runs that started earlier count, so the two can never wait for each other.
set -euo pipefail
other=$1
for i in $(seq 1 100); do
  busy=$(gh api "repos/$GITHUB_REPOSITORY/actions/workflows/$other/runs?branch=main&event=push&per_page=20" \
    --jq "[.workflow_runs[] | select(.id < $GITHUB_RUN_ID and .status != \"completed\")] | length")
  [ "$busy" = 0 ] && { echo "no older $other run is active"; exit 0; }
  [ $((i % 5)) = 1 ] && echo "waiting for $busy older $other run(s)"
  sleep 20
done
echo "::error::$other is still running after 33 minutes; run this deploy again when it is done"
exit 1
