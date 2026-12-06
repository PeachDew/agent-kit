#!/bin/bash
# Run the find-docs cells, one caliper process at a time. Each cell is model:arm:spec (spec under .caliper/specs, .v1 copy).
# Arm none is the candidate spec with --ablate find-docs. A cell whose result JSON exists is skipped, so the script resumes.
# After each cell the count of infra_error attempts is printed: those are not results and are rerun into
# .caliper/out/find-docs-<model>-<arm>-rerun<N>.json (analyze.py merges them).
export CALIPER_TELEMETRY_DISABLED=1
cd /Users/raymond/agent-kit || exit 1
PY=~/.local/share/uv/tools/caliper-eval/bin/python
for cell in claude-sonnet-5-5:none:find-docs claude-sonnet-5-5:orig:find-docs-original claude-sonnet-5-5:cand:find-docs claude-opus-5-5:none:find-docs claude-opus-5-5:cand:find-docs; do
  IFS=: read -r m arm spec <<< "$cell"
  out=.caliper/out/find-docs-$m-$arm
  [ -f "$out.json" ] && { echo "$m $arm exists, skipped"; continue; }
  extra=""
  [ "$arm" = none ] && extra="--ablate find-docs"
  EVAL_MODEL=$m EVAL_ARM=$arm caliper run ".caliper/specs/$spec.v1.eval.yaml" --k 3 --timeout 900 --no-user-customizations \
    --model "claude-code:$m" $extra --output "$out.json" > "$out.log" 2>&1
  echo "$m $arm exit=$?"
  [ -f "$out.json" ] && $PY -c "import json,sys,collections; d=json.load(open(sys.argv[1])); print('  outcomes:', dict(collections.Counter(a['outcome'] for t in d['task_results'] for a in t['attempts'])))" "$out.json"
done
