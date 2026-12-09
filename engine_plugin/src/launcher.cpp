#include <windows.h>
#include <cstdio>
#include <string>

int WINAPI WinMain(HINSTANCE, HINSTANCE, LPSTR, int) {
    STARTUPINFOA si{};
    PROCESS_INFORMATION pi{};
    si.cb = sizeof(si);

    char cmdLine[] = "StarCraft.exe";
    if (!CreateProcessA(
            nullptr,
            cmdLine,
            nullptr,
            nullptr,
            FALSE,
            CREATE_SUSPENDED,
            nullptr,
            nullptr,
            &si,
            &pi)) {
        MessageBoxA(
            nullptr,
            "StarCraft.exe (1.16.1)를 찾을 수 없습니다.\n스타크래프트 1.16.1 폴더 안에 SCRE_Launcher.exe와 SCRE_Engine.dll을 배치해 주세요.",
            "StarCraft Revolution Engine Launcher",
            MB_ICONERROR | MB_OK);
        return 1;
    }

    const char* dllName = "SCRE_Engine.dll";
    size_t dllPathLen = strlen(dllName) + 1;
    LPVOID remoteMem = VirtualAllocEx(pi.hProcess, nullptr, dllPathLen, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
    if (remoteMem) {
        WriteProcessMemory(pi.hProcess, remoteMem, dllName, dllPathLen, nullptr);
        HMODULE hKernel32 = GetModuleHandleA("kernel32.dll");
        LPTHREAD_START_ROUTINE loadLibAddr = reinterpret_cast<LPTHREAD_START_ROUTINE>(
            GetProcAddress(hKernel32, "LoadLibraryA"));
        HANDLE hThread = CreateRemoteThread(pi.hProcess, nullptr, 0, loadLibAddr, remoteMem, 0, nullptr);
        if (hThread) {
            WaitForSingleObject(hThread, 5000);
            CloseHandle(hThread);
        }
        VirtualFreeEx(pi.hProcess, remoteMem, 0, MEM_RELEASE);
    }

    ResumeThread(pi.hThread);
    CloseHandle(pi.hThread);
    CloseHandle(pi.hProcess);
    return 0;
}
