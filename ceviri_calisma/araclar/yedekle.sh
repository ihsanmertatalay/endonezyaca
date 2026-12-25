#!/bin/bash
# 15 dakikada bir çevirileri commit + push eder
cd /home/user/endonezyaca || exit 1
end=$((SECONDS+${1:-7000}))
while [ $SECONDS -lt $end ]; do
  sleep 900
  git add ceviri_calisma >/dev/null 2>&1
  if ! git diff --cached --quiet; then
    n=$(ls ceviri_calisma/parcalar/*.id.txt 2>/dev/null | wc -l)
    git commit -qm "Çeviri ilerlemesi: $n parça

Co-Authored-By: Claude Opus 5.6 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01GwUAWMQXEWNnGRhAazKREU"
    for i in 1 2 3 4; do git push -q -u origin claude/bold-mayer-9tolgs && break; sleep $((2**i)); done
  fi
done
