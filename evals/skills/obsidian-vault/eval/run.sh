#!/bin/bash
# Run the obsidian-vault cells (claude-sonnet-5-5 x arms none, with), one caliper process at a time.
# A cell whose result JSON already exists is skipped, so the script can be rerun to resume.
#
# Guard on the owner's real vault: a marker is touched once, before the first
# obsidian-vault attempt (smoke included). After every caliper process, files and
# directories in the real vault newer than the marker are counted, and so are all
# its files (a deletion changes the total). Any change stops the run at once. Only
# names and counts are read there, never note contents.
#
# Usage: run.sh          full run, k=3, metrics to eval/metrics.jsonl
#        run.sh smoke    one attempt per task with the skill, metrics to eval/metrics-smoke.jsonl
export CALIPER_TELEMETRY_DISABLED=1
cd /Users/raymond/agent-kit || exit 1
SKILL=obsidian-vault
EVAL=evals/skills/$SKILL/eval
SPEC=.caliper/specs/$SKILL.v1.eval.yaml
REAL=/Users/raymond/Documents/Peachdew
MARK=.caliper/$SKILL-guard.marker
GLOG=.caliper/out/$SKILL-guard.log
if [ ! -f "$MARK" ]; then
  touch "$MARK"
  find "$REAL" -type f | wc -l | tr -d ' ' > "$MARK.count"
fi
guard() {
  local f d t
  f=$(find "$REAL" -newer "$MARK" -type f | wc -l | tr -d ' ')
  d=$(find "$REAL" -newer "$MARK" -type d | wc -l | tr -d ' ')
  t=$(find "$REAL" -type f | wc -l | tr -d ' ')
  echo "$(date '+%F %T') after $1: newer files=$f newer dirs=$d total files=$t (at marker $(cat "$MARK.count"))" | tee -a "$GLOG"
  if [ "$f" != 0 ] || [ "$d" != 0 ] || [ "$t" != "$(cat "$MARK.count")" ]; then
    echo "GUARD TRIPPED: stopping all obsidian-vault runs" | tee -a "$GLOG"
    exit 3
  fi
}
guard "start"
if [ "$1" = smoke ]; then
  out=.caliper/out/$SKILL-smoke
  SKILL_METRICS=$PWD/$EVAL/metrics-smoke.jsonl EVAL_MODEL=claude-sonnet-5-5 EVAL_ARM=with \
    caliper run "$SPEC" --k 1 --timeout 900 --no-user-customizations \
    --model claude-code:claude-sonnet-5-5 --output "$out.json" > "$out.log" 2>&1
  echo "smoke exit=$?"
  guard smoke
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
    guard "$m $arm"
  done
done
