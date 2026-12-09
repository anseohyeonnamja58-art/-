#include <windows.h>
#include <cstdio>

int main() {
    STARTUPINFOA si = { sizeof(si) };
    PROCESS_INFORMATION pi = { 0 };

    if (!CreateProcessA(
        "StarCraft.exe",
        nullptr,
        nullptr,
        nullptr,
        FALSE,
        CREATE_SUSPENDED,
        nullptr,
        nullptr,
        &si,
        &pi)) {
        MessageBoxA(nullptr,
            "StarCraft.exe를 찾을 수 없습니다.\nSCRE_Launcher.exe와 SCRE_Engine.dll을 스타크래프트 1.16.1 폴더에 넣어주세요.",
            "StarCraft Revolution Launcher", MB_ICONERROR);
        return 1;
    }

    const char* dllPath = "SCRE_Engine.dll";
    LPVOID remoteMem = VirtualAllocEx(pi.hProcess, nullptr, strlen(dllPath) + 1, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE);
    if (remoteMem) {
        WriteProcessMemory(pi.hProcess, remoteMem, dllPath, strlen(dllPath) + 1, nullptr);
        HMODULE hKernel32 = GetModuleHandleA("kernel32.dll");
        LPTHREAD_START_ROUTINE loadLib = reinterpret_cast<LPTHREAD_START_ROUTINE>(GetProcAddress(hKernel32, "LoadLibraryA"));
        HANDLE hThread = CreateRemoteThread(pi.hProcess, nullptr, 0, loadLib, remoteMem, 0, nullptr);
        if (hThread) {
            WaitForSingleObject(hThread, INFINITE);
            CloseHandle(hThread);
        }
        VirtualFreeEx(pi.hProcess, remoteMem, 0, MEM_RELEASE);
    }

    ResumeThread(pi.hThread);
    CloseHandle(pi.hThread);
    CloseHandle(pi.hProcess);
    return 0;
}
