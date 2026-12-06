#!/bin/bash
# Second candidate, natural activation, tasks R1 W1 M1 P1 N1; one caliper process at a time.
export CALIPER_TELEMETRY_DISABLED=1
cd /Users/raymond/agent-kit || exit 1
for m in claude-sonnet-5-5 claude-opus-5-5; do
  out=.caliper/out/cd-$m-candidate2
  [ -f "$out.json" ] && { echo "$m candidate2 exists, skipped"; continue; }
  EVAL_MODEL=$m EVAL_ARM=candidate2 caliper run .caliper/specs/codebase-design-candidate2.v1.eval.yaml --k 3 --timeout 900 \
    --no-user-customizations --model "claude-code:$m" --output "$out.json" > "$out.log" 2>&1
  echo "$m candidate2 exit=$?"
done
