#!/bin/sh
# Запуск усіх перевірок гри. Використання: tests/run_all.sh [шлях/до/index.html]
# Потрібно: python3, пакет playwright (pip install playwright) і Chrome/Chromium.
# Якщо Chrome не в /usr/bin/google-chrome:  CHROME=/шлях/до/chrome tests/run_all.sh
cd "$(dirname "$0")" || exit 1
F="$(cd .. && pwd)/index.html"
[ -n "$1" ] && F="$1"
fail=0
for t in regress features drag robust layout daily touch tabs clients ach series6 home growth tools skills boxes museum ads cosmetics series7; do
  printf '%-9s ' "$t"
  out=$(python3 -I "$t.py" "$F" 2>&1); rc=$?
  echo "$out" | grep -E "RESULT|LAYOUT PROBLEMS" | tail -1
  if [ $rc -ne 0 ]; then echo "$out" | grep -E "FAIL|PROBLEMS|Error" | head -8; fail=1; fi
done
printf '%-9s ' fuzz
out=$(python3 -I fuzz.py "$F" 1 300 2>&1); rc=$?
echo "$out" | grep -E "INVARIANT|PAGE ERRORS" | tr '\n' ' '; echo
[ $rc -ne 0 ] && { echo "$out" | head -5; fail=1; }
[ $fail -eq 0 ] && echo "УСЕ ДОБРЕ" || echo "ЄСТЬ ПОМИЛКИ"
exit $fail
