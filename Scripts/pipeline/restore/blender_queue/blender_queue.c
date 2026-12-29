// Stands in for blender.exe so that only one Blender runs at a time on this PC. Passes everything on to blender_real.exe.
// The mutex is released by Windows if this process dies; the job object ends Blender with it.
#include <windows.h>
#include <stdio.h>
#include <wchar.h>
int wmain(void)
{
    wchar_t exe[MAX_PATH], *slash;
    GetModuleFileNameW(NULL, exe, MAX_PATH);
    slash = wcsrchr(exe, L'\\');
    wcscpy_s(slash + 1, MAX_PATH - (slash + 1 - exe), L"blender_real.exe");
    wchar_t *args = GetCommandLineW();
    if (*args == L'"') { for (++args; *args && *args != L'"'; ++args); if (*args) ++args; }
    else while (*args && *args != L' ' && *args != L'\t') ++args;
    size_t size = wcslen(exe) + wcslen(args) + 4;
    wchar_t *line = (wchar_t *)HeapAlloc(GetProcessHeap(), 0, size * sizeof(wchar_t));
    swprintf_s(line, size, L"\"%s\"%s", exe, args);
    HANDLE turn = CreateMutexW(NULL, FALSE, L"Local\\PWBlenderOneAtATime");
    ULONGLONG start = GetTickCount64();
    if (WaitForSingleObject(turn, 0) == WAIT_TIMEOUT)
    {
        printf("[queue] another Blender is running, waiting for a turn\n"); fflush(stdout);
        WaitForSingleObject(turn, INFINITE);
        printf("[queue] waited %llu s\n", (GetTickCount64() - start) / 1000); fflush(stdout);
    }
    HANDLE job = CreateJobObjectW(NULL, NULL);
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION limit = {0};
    limit.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE;
    SetInformationJobObject(job, JobObjectExtendedLimitInformation, &limit, sizeof limit);
    STARTUPINFOW si = {sizeof si};
    PROCESS_INFORMATION pi;
    if (!CreateProcessW(exe, line, NULL, NULL, TRUE, CREATE_SUSPENDED, NULL, NULL, &si, &pi))
    { fprintf(stderr, "cannot start blender_real.exe: %lu\n", GetLastError()); return 127; }
    AssignProcessToJobObject(job, pi.hProcess);
    ResumeThread(pi.hThread);
    WaitForSingleObject(pi.hProcess, INFINITE);
    DWORD code = 1;
    GetExitCodeProcess(pi.hProcess, &code);
    ReleaseMutex(turn);
    return (int)code;
}
