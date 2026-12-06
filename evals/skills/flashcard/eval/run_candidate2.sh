#!/bin/bash
# Cells for the file-based flashcard rewrite (eval/candidate2/SKILL.md), one caliper process
# at a time, claude-sonnet-5-5:
#   cand2  F1-F6 with candidate2
#   none   F4-F6 with the skill ablated
# No anki-tool stub and no PATH change: the rewrite must not call it.
# A cell whose result JSON already exists is skipped, so the script can be rerun to resume.
#
# The skill resolves the Obsidian vault, so every attempt gets a fake vault in its isolated
# HOME, and the owner's real vault is guarded: a marker is touched once before the first
# attempt of this run; after every caliper process, files and directories newer than the
# marker and the total file count are read; any change stops the run. Only names and counts
# are read there, never note contents.
#
# Usage: run_candidate2.sh          full run, k=3, metrics to eval/metrics.jsonl
#        run_candidate2.sh smoke    one attempt per task of the cand2 spec, metrics to eval/metrics-smoke.jsonl
export CALIPER_TELEMETRY_DISABLED=1
cd /Users/raymond/agent-kit || exit 1
SKILL=flashcard
EVAL=evals/skills/$SKILL/eval
REAL=/Users/raymond/Documents/Peachdew
MARK=.caliper/$SKILL-guard-candidate2.marker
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
    echo "GUARD TRIPPED: stopping all flashcard runs" | tee -a "$GLOG"
    exit 3
  fi
}
guard start
m=claude-sonnet-5-5
if [ "$1" = smoke ]; then
  out=.caliper/out/$SKILL-candidate2-smoke
  SKILL_METRICS=$PWD/$EVAL/metrics-smoke.jsonl EVAL_MODEL=$m EVAL_ARM=cand2 \
    caliper run .caliper/specs/$SKILL-candidate2.v1.eval.yaml --k 1 --timeout 900 --no-user-customizations \
    --model "claude-code:$m" --output "$out.json" > "$out.log" 2>&1
  echo "smoke exit=$?"
  guard smoke
  exit 0
fi
for arm in cand2 none; do
  # The earlier anki-tool run already owns flashcard-<model>-none.json.
  cell=$arm; [ "$arm" = none ] && cell=files-none
  out=.caliper/out/$SKILL-$m-$cell
  [ -f "$out.json" ] && { echo "$arm exists, skipped"; continue; }
  if [ "$arm" = cand2 ]; then
    spec=.caliper/specs/$SKILL-candidate2.v1.eval.yaml; extra=""
  else
    spec=.caliper/specs/$SKILL-candidate2-f456.v1.eval.yaml; extra="--ablate $SKILL"
  fi
  EVAL_MODEL=$m EVAL_ARM=$arm caliper run "$spec" --k 3 --timeout 900 --no-user-customizations \
    --model "claude-code:$m" $extra --output "$out.json" > "$out.log" 2>&1
  echo "$arm exit=$?"
  guard "$arm"
done
