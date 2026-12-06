#!/bin/bash
# Run the six codebase-design cells (2 models x 3 arms), one caliper process at a time.
# A cell whose result JSON already exists is skipped, so the script can be rerun to resume.
export CALIPER_TELEMETRY_DISABLED=1
cd /Users/raymond/agent-kit || exit 1
for m in claude-sonnet-5-5 claude-opus-5-5; do
  for arm in abl current candidate; do
    out=.caliper/out/cd-$m-$arm
    [ -f "$out.json" ] && { echo "$m $arm exists, skipped"; continue; }
    spec=.caliper/specs/codebase-design.v1.eval.yaml
    extra=""
    [ "$arm" = candidate ] && spec=.caliper/specs/codebase-design-candidate.v1.eval.yaml
    [ "$arm" = abl ] && extra="--ablate codebase-design"
    EVAL_MODEL=$m EVAL_ARM=$arm caliper run "$spec" --k 3 --timeout 900 --no-user-customizations \
      --model "claude-code:$m" $extra --output "$out.json" > "$out.log" 2>&1
    echo "$m $arm exit=$?"
  done
done
