#!/bin/bash
# Follow-up cells for the trimmed obsidian-vault skill (eval/candidate2/SKILL.md), one caliper
# process at a time, claude-sonnet-5-5:
#   cand2      O1-O4 against candidate2
#   with, none O4 only against the shipped skill (none: --ablate obsidian-vault)
# A cell whose result JSON already exists is skipped, so the script can be rerun to resume.
#
# Guard on the owner's real vault, as in run.sh but with its own marker touched once
# before the first attempt of this follow-up: files and directories newer than the
# marker, and the total file count, are read after every caliper process; any change
# stops the run. Only names and counts are read there, never note contents.
#
# Usage: run_candidate2.sh          full run, k=3, metrics to eval/metrics.jsonl
#        run_candidate2.sh smoke    one attempt per task of the cand2 spec, metrics to eval/metrics-smoke.jsonl
export CALIPER_TELEMETRY_DISABLED=1
cd /Users/raymond/agent-kit || exit 1
SKILL=obsidian-vault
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
  echo "$(date '+%F %T') candidate2 run, after $1: newer files=$f newer dirs=$d total files=$t (at marker $(cat "$MARK.count"))" | tee -a "$GLOG"
  if [ "$f" != 0 ] || [ "$d" != 0 ] || [ "$t" != "$(cat "$MARK.count")" ]; then
    echo "GUARD TRIPPED: stopping all obsidian-vault runs" | tee -a "$GLOG"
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
for cell in cand2 o4-with o4-none; do
  out=.caliper/out/$SKILL-$m-$cell
  [ -f "$out.json" ] && { echo "$cell exists, skipped"; continue; }
  extra=""
  case $cell in
    cand2) spec=.caliper/specs/$SKILL-candidate2.v1.eval.yaml; arm=cand2 ;;
    o4-with) spec=.caliper/specs/$SKILL-o4.v1.eval.yaml; arm=with ;;
    o4-none) spec=.caliper/specs/$SKILL-o4.v1.eval.yaml; arm=none; extra="--ablate $SKILL" ;;
  esac
  EVAL_MODEL=$m EVAL_ARM=$arm caliper run "$spec" --k 3 --timeout 900 --no-user-customizations \
    --model "claude-code:$m" $extra --output "$out.json" > "$out.log" 2>&1
  echo "$cell exit=$?"
  guard "$cell"
done
