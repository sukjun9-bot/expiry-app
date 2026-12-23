#!/bin/sh
# 약장 앱 시험을 모두 돌려요(1~2분). 통과한 줄은 숨기고 실패만 보여 줘요.
cd "$(dirname "$0")" || exit 1
bad=0; out=$(mktemp)
for t in t_*.py; do
  python3 "$t" > "$out" 2>&1 || bad=1
  echo "== $t · 통과 $(grep -c '^PASS' "$out")"; grep -v '^PASS' "$out"
done
rm -f "$out"
[ $bad = 0 ] && echo "모두 통과했어요" || echo "실패한 시험이 있어요"
exit $bad
