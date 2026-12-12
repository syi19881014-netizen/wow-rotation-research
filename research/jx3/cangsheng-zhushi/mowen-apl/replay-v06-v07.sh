#!/usr/bin/env bash
set -euo pipefail
base="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
cp "$base"/artifacts/* "$tmp"/
cp "$base"/data/mowen_reference_events.csv "$tmp"/
(
  cd "$tmp"
  python3 mowen_v06_audit.py
  python3 mowen_v07_damage_proxy.py
  python3 mowen_v07_timing_stress.py
)
names=(
 mowen_apl_v06_280s.csv mowen_apl_v06_300s.csv mowen_v06_benchmark.csv
 mowen_v06_cooldown_audit.csv mowen_v06_dot_totals.csv mowen_v06_params.json
 mowen_v06_qufeng_audit.csv mowen_v06_snow.csv mowen_v06_sword_audit.csv
 mowen_v07_buff_stress.csv mowen_v07_reference_hits.csv mowen_v07_sensitivity.csv
 mowen_v07_skill_audit.csv mowen_v07_timing.csv mowen_v07_v06_hits.csv
)
for name in "${names[@]}"; do
  cmp "$tmp/$name" "$base/artifacts/$name"
done
printf 'Verified %s frozen outputs (V0.6/V0.7).\n' "${#names[@]}"
