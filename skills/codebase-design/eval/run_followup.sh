#!/bin/bash
# Follow-up cells, one caliper process at a time; existing result JSONs are skipped.
#   candidate-forced: W1 and M1 with "Use the codebase-design skill." prefixed, candidate skill
#   P1 (planning task): abl, current, candidate
export CALIPER_TELEMETRY_DISABLED=1
cd /Users/raymond/agent-kit || exit 1
run() {  # model arm spec out [extra...]
  local m=$1 arm=$2 spec=$3 out=$4; shift 4
  [ -f "$out.json" ] && { echo "$m $arm exists, skipped"; return; }
  EVAL_MODEL=$m EVAL_ARM=$arm caliper run "$spec" --k 3 --timeout 900 --no-user-customizations \
    --model "claude-code:$m" "$@" --output "$out.json" > "$out.log" 2>&1
  echo "$m $arm $(basename $spec) exit=$?"
}
for m in claude-sonnet-5-5 claude-opus-5-5; do
  run $m candidate-forced .caliper/specs/codebase-design-forced.v1.eval.yaml .caliper/out/cd-$m-candidate-forced
done
for m in claude-sonnet-5-5 claude-opus-5-5; do
  run $m abl .caliper/specs/codebase-design-p1.v1.eval.yaml .caliper/out/cd-p1-$m-abl --ablate codebase-design
  run $m current .caliper/specs/codebase-design-p1.v1.eval.yaml .caliper/out/cd-p1-$m-current
  run $m candidate .caliper/specs/codebase-design-p1-candidate.v1.eval.yaml .caliper/out/cd-p1-$m-candidate
done
