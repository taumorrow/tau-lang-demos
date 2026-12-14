#!/usr/bin/env bash
# sha256_run_all.sh - self-check for the SHA-256 series.
#
# Every sha256_*.tau file declares its expected outputs in its header:
#   # EXPECTED-RESULTS: T F ...        (values of the %N result lines, in
#                                      order - as in nomic_run_all.sh)
#   # EXPECTED-FIELDS: st[64] d0=... ok=1
#                                     (members of one record line of a run;
#                                      the values are 32-bit words or bits)
#   # EXPECTED-SOLVE: s a=... b=...    (one "s.a := ..." line per member,
#                                      printed by a solve query)
# EXPECTED-FIELDS and EXPECTED-SOLVE extend the contract family of
# nomic_run_all.sh to records with many members and to solve answers.
# The values in the headers come from the reference computation in
# sha256/reference.py (run it with --check to compare those of parts
# 05, 07 and 08).
#
#   TAU_BIN=/path/to/tau ./sha256_run_all.sh      (default: `tau` on PATH)
#   TAU_TIMEOUT=600 ./sha256_run_all.sh           (seconds per file)
#   TAU_ARGS="..." ./sha256_run_all.sh            (extra flags for tau)
set -u
TAU_BIN="${TAU_BIN:-tau}"
TAU_TIMEOUT="${TAU_TIMEOUT:-600}"
TAU_ARGS="${TAU_ARGS-}"
cd "$(dirname "$0")"
strip_ansi() { sed 's/\x1b\[[0-9;?]*[a-zA-Z]//g'; }
fail=0; total=0

for f in sha256_[0-9]*.tau; do
  total=$((total+1))
  if LC_ALL=C grep -qP '[^\x00-\x7F]' "$f"; then
    echo "FAIL  $f (non-ASCII content)"; fail=$((fail+1)); continue
  fi
  head=$(sed '/^set charvar off/q' "$f")
  out=$(timeout "$TAU_TIMEOUT" "$TAU_BIN" -q $TAU_ARGS < "$f" 2>&1 | strip_ansi)
  ok=1; detail=""
  exp_res=$(printf '%s\n' "$head" | grep -m1 '^# EXPECTED-RESULTS:' | sed 's/^# EXPECTED-RESULTS: *//')
  act_res=$(printf '%s\n' "$out" | grep -oE '^%[0-9]+: .*' | sed 's/^%[0-9]*: //' | paste -sd' ' -)
  [ "$act_res" = "$exp_res" ] || { ok=0; detail="results: got [$act_res] want [$exp_res]"; }
  while read -r _ _ rec pairs; do
    [ -n "$rec" ] || continue
    line=$(printf '%s\n' "$out" | grep -F -m1 "$rec := {")
    if [ -z "$line" ]; then ok=0; detail="$detail $rec: no record line"; continue; fi
    for p in $pairs; do
      m=${p%%=*}; v=${p#*=}
      printf '%s' "$line" | grep -qE "[{ ,]$m: \"?$v\"?[ ,}]" || { ok=0; detail="$detail $rec.$m want $v"; }
    done
  done < <(printf '%s\n' "$head" | grep '^# EXPECTED-FIELDS:')
  while read -r _ _ var pairs; do
    [ -n "$var" ] || continue
    for p in $pairs; do
      m=${p%%=*}; v=${p#*=}
      printf '%s\n' "$out" | grep -qE "^[[:space:]]*$var\.$m := \{? *$v( |\}|$)" || { ok=0; detail="$detail $var.$m want $v"; }
    done
  done < <(printf '%s\n' "$head" | grep '^# EXPECTED-SOLVE:')
  if [ "$ok" = 1 ]; then echo "PASS  $f"; else echo "FAIL  $f ($detail)"; fail=$((fail+1)); fi
done

echo
if [ "$fail" = 0 ]; then
  echo "ALL PASS ($total files) - every annotated claim of the series holds on this binary."
else
  echo "$fail of $total files FAILED - see above."
fi
exit "$fail"
