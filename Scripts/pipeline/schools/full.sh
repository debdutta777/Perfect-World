rm -f /d/PWWork/schools/full.done
cd /d/PWWork/worktrees/w-school
B=${1:-D:/b/us}
C=/d/TOOLS/CMake/bin
{ $C/cmake.exe -S . -B $B -A x64 && $C/cmake.exe --build $B --config Release --parallel 6 && $B/Release/pwcontent.exe manifest Data/Content Data/Content/manifest.json && $C/ctest.exe --test-dir $B -C Release --output-on-failure -j 4; echo "exit $?"; } > /d/PWWork/schools/full.log 2>&1
echo done > /d/PWWork/schools/full.done
