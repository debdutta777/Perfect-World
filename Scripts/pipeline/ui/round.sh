# round.sh <n> <views> [filters]: build, pictures, tests
cd /d/PWWork/ui_design/build
powershell -File build.ps1 -Log b$1; echo "build $(cat b$1.done)"; iconv -f utf-16 -t utf-8 b$1.log | grep -E "error |error:|warning C|fatal" | head -30
grep -q "exit 0" b$1.done || exit 1
[ "$2" = none ] || { powershell -File look.ps1 -Log n$1 -Scenario ui_new_life -Step creation -Views $2; cat n$1.log; }
[ -z "$3" ] || { powershell -File tests.ps1 -Log t$1 -Filters "$3"; cat t$1.done; grep -c "Result={Success}" t$1.log; grep -E "Result=\{Fail|LogAutomationController: Error" t$1.log | head -40; }
