#!/bin/bash
# Run the find-docs lookup-policy cells (2 models x 4 arms, tasks V1 V2 V3), one caliper process at a time.
# Arms: none (v1 AGENTS.md, --ablate find-docs), line (AGENTS.md with the docs line, --ablate find-docs),
# cand2 (candidate2, v1 AGENTS.md), cand2line (candidate2, AGENTS.md with the docs line).
# A cell whose result JSON exists is skipped, so the script resumes. infra_error attempts are not results:
# rerun them into .caliper/out/find-docs-policy-<model>-<arm>-rerun<N>.json (analyze.py merges them).
export CALIPER_TELEMETRY_DISABLED=1
cd /Users/raymond/agent-kit || exit 1
PY=~/.local/share/uv/tools/caliper-eval/bin/python
for m in claude-sonnet-5-5 claude-opus-5-5; do
  for arm in none line cand2 cand2line; do
    out=.caliper/out/find-docs-policy-$m-$arm
    [ -f "$out.json" ] && { echo "$m $arm exists, skipped"; continue; }
    tag=v1; extra=""
    case $arm in line|cand2line) tag=v1docs;; esac
    case $arm in none|line) extra="--ablate find-docs";; esac
    EVAL_MODEL=$m EVAL_ARM=$arm caliper run ".caliper/specs/find-docs-policy.$tag.eval.yaml" --k 3 --timeout 900 \
      --no-user-customizations --model "claude-code:$m" $extra --output "$out.json" > "$out.log" 2>&1
    echo "$m $arm exit=$?"
    [ -f "$out.json" ] && $PY -c "import json,sys,collections; d=json.load(open(sys.argv[1])); print('  outcomes:', dict(collections.Counter(a['outcome'] for t in d['task_results'] for a in t['attempts'])))" "$out.json"
  done
done
