#!/bin/bash
# Planning task P1 with the third candidate, natural activation; one caliper process at a time.
export CALIPER_TELEMETRY_DISABLED=1
cd /Users/raymond/agent-kit || exit 1
for m in claude-sonnet-5-5 claude-opus-5-5; do
  out=.caliper/out/cd-p1-$m-candidate3
  [ -f "$out.json" ] && { echo "$m p1 candidate3 exists, skipped"; continue; }
  EVAL_MODEL=$m EVAL_ARM=candidate3 caliper run .caliper/specs/codebase-design-p1-candidate3.v1.eval.yaml --k 3 --timeout 900 \
    --no-user-customizations --model "claude-code:$m" --output "$out.json" > "$out.log" 2>&1
  echo "$m p1 candidate3 exit=$?"
done
