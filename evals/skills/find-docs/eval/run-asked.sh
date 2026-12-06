#!/bin/bash
# Run the find-docs explicit-request cells (2 models x arms none, cand2; task E1), one caliper process at a time.
# A cell whose result JSON exists is skipped, so the script resumes.
export CALIPER_TELEMETRY_DISABLED=1
cd /Users/raymond/agent-kit || exit 1
PY=~/.local/share/uv/tools/caliper-eval/bin/python
for m in claude-sonnet-5-5 claude-opus-5-5; do
  for arm in none cand2; do
    out=.caliper/out/find-docs-asked-$m-$arm
    [ -f "$out.json" ] && { echo "$m $arm exists, skipped"; continue; }
    extra=""
    [ "$arm" = none ] && extra="--ablate find-docs"
    EVAL_MODEL=$m EVAL_ARM=$arm caliper run .caliper/specs/find-docs-asked.v1.eval.yaml --k 3 --timeout 900 \
      --no-user-customizations --model "claude-code:$m" $extra --output "$out.json" > "$out.log" 2>&1
    echo "$m $arm exit=$?"
    [ -f "$out.json" ] && $PY -c "import json,sys,collections; d=json.load(open(sys.argv[1])); print('  outcomes:', dict(collections.Counter(a['outcome'] for t in d['task_results'] for a in t['attempts'])))" "$out.json"
  done
done
