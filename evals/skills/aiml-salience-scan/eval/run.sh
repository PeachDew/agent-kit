#!/bin/bash
# Run the aiml-salience-scan cells (claude-sonnet-5-5 x arms none, with), one caliper process at a time.
# A cell whose result JSON already exists is skipped, so the script can be rerun to resume.
# Usage: run.sh          full run, k=3, metrics to eval/metrics.jsonl
#        run.sh smoke    one attempt per task with the skill, metrics to eval/metrics-smoke.jsonl
export CALIPER_TELEMETRY_DISABLED=1
cd /Users/raymond/agent-kit || exit 1
SKILL=aiml-salience-scan
EVAL=evals/skills/$SKILL/eval
SPEC=.caliper/specs/$SKILL.v1.eval.yaml
if [ "$1" = smoke ]; then
  out=.caliper/out/$SKILL-smoke
  SKILL_METRICS=$PWD/$EVAL/metrics-smoke.jsonl EVAL_MODEL=claude-sonnet-5-5 EVAL_ARM=with \
    caliper run "$SPEC" --k 1 --timeout 900 --no-user-customizations \
    --model claude-code:claude-sonnet-5-5 --output "$out.json" > "$out.log" 2>&1
  echo "smoke exit=$?"
  exit 0
fi
for m in claude-sonnet-5-5; do
  for arm in none with; do
    out=.caliper/out/$SKILL-$m-$arm
    [ -f "$out.json" ] && { echo "$m $arm exists, skipped"; continue; }
    extra=""
    [ "$arm" = none ] && extra="--ablate $SKILL"
    EVAL_MODEL=$m EVAL_ARM=$arm caliper run "$SPEC" --k 3 --timeout 900 --no-user-customizations \
      --model "claude-code:$m" $extra --output "$out.json" > "$out.log" 2>&1
    echo "$m $arm exit=$?"
  done
done
