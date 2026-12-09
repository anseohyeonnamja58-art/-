#include <windows.h>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <string>
#include <vector>
#include "../include/bw_1161_offsets.h"

struct EngineConfig {
    int max_supply = 200;
    int max_selection_limit = 12;
    int production_queue_size = 5;
    bool multi_building_production = false;
    bool auto_worker_mine = false;
    bool auto_production = false;
    bool auto_research = false;
    int mineral_gather_amount = 8;
    int gas_gather_amount = 8;
    int global_build_speed_percent = 100;
    int start_minerals = 50;
    int start_gas = 0;
    int ai_aggression = 50;
    bool ai_use_counter_units = true;
};

typedef BOOL (WINAPI *SFileOpenFileEx_t)(HANDLE hMpq, const char* szFileName, DWORD dwSearchScope, HANDLE* phFile);
static SFileOpenFileEx_t g_OrigSFileOpenFileEx = nullptr;
static EngineConfig g_Config;
static bool g_Running = true;

BOOL WINAPI Hook_SFileOpenFileEx(HANDLE hMpq, const char* szFileName, DWORD dwSearchScope, HANDLE* phFile) {
    if (szFileName != nullptr && dwSearchScope != 0xFFFFFFFF) {
        char localPath[MAX_PATH] = { 0 };
        std::snprintf(localPath, sizeof(localPath), "scre_mod\\%s", szFileName);
        if (GetFileAttributesA(localPath) != INVALID_FILE_ATTRIBUTES) {
            return g_OrigSFileOpenFileEx(nullptr, localPath, 0xFFFFFFFF, phFile);
        }
    }
    return g_OrigSFileOpenFileEx(hMpq, szFileName, dwSearchScope, phFile);
}

void InstallStormIATHook() {
    HMODULE hExe = GetModuleHandleA(nullptr);
    if (!hExe) return;
    auto* dos = reinterpret_cast<IMAGE_DOS_HEADER*>(hExe);
    if (dos->e_magic != IMAGE_DOS_SIGNATURE) return;
    auto* nt = reinterpret_cast<IMAGE_NT_HEADERS*>(reinterpret_cast<uint8_t*>(hExe) + dos->e_lfanew);
    auto& dir = nt->OptionalHeader.DataDirectory[IMAGE_DIRECTORY_ENTRY_IMPORT];
    if (!dir.VirtualAddress) return;

    auto* imp = reinterpret_cast<IMAGE_IMPORT_DESCRIPTOR*>(reinterpret_cast<uint8_t*>(hExe) + dir.VirtualAddress);
    for (; imp->Name != 0; ++imp) {
        const char* dllName = reinterpret_cast<const char*>(reinterpret_cast<uint8_t*>(hExe) + imp->Name);
        if (_stricmp(dllName, "storm.dll") != 0) continue;

        auto* ilt = reinterpret_cast<IMAGE_THUNK_DATA*>(reinterpret_cast<uint8_t*>(hExe) + imp->OriginalFirstThunk);
        auto* iat = reinterpret_cast<IMAGE_THUNK_DATA*>(reinterpret_cast<uint8_t*>(hExe) + imp->FirstThunk);
        for (; ilt->u1.AddressOfData != 0; ++ilt, ++iat) {
            if (IMAGE_SNAP_BY_ORDINAL(ilt->u1.Ordinal) && IMAGE_ORDINAL(ilt->u1.Ordinal) == 268) {
                DWORD oldProtect = 0;
                if (VirtualProtect(&iat->u1.Function, sizeof(ULONG_PTR), PAGE_READWRITE, &oldProtect)) {
                    g_OrigSFileOpenFileEx = reinterpret_cast<SFileOpenFileEx_t>(iat->u1.Function);
                    iat->u1.Function = reinterpret_cast<ULONG_PTR>(&Hook_SFileOpenFileEx);
                    VirtualProtect(&iat->u1.Function, sizeof(ULONG_PTR), oldProtect, &oldProtect);
                }
                return;
            }
        }
    }
}

void LoadRuntimeConfig() {
    std::ifstream file("scre_runtime.json");
    if (!file.is_open()) return;

    std::string content((std::istreambuf_iterator<char>(file)), std::istreambuf_iterator<char>());
    auto extractInt = [&](const std::string& key, int defVal) -> int {
        size_t pos = content.find("\"" + key + "\"");
        if (pos == std::string::npos) return defVal;
        size_t colon = content.find(":", pos);
        if (colon == std::string::npos) return defVal;
        return std::atoi(content.c_str() + colon + 1);
    };
    auto extractBool = [&](const std::string& key, bool defVal) -> bool {
        size_t pos = content.find("\"" + key + "\"");
        if (pos == std::string::npos) return defVal;
        size_t colon = content.find(":", pos);
        if (colon == std::string::npos) return defVal;
        size_t comma = content.find(",", colon);
        size_t brace = content.find("}", colon);
        size_t endPos = (comma < brace) ? comma : brace;
        return content.find("true", colon) < endPos;
    };

    g_Config.max_supply = extractInt("max_supply", 200);
    g_Config.max_selection_limit = extractInt("max_selection_limit", 12);
    g_Config.production_queue_size = extractInt("production_queue_size", 5);
    g_Config.multi_building_production = extractBool("multi_building_production", false);
    g_Config.auto_worker_mine = extractBool("auto_worker_mine", false);
    g_Config.auto_production = extractBool("auto_production", false);
    g_Config.auto_research = extractBool("auto_research", false);
    g_Config.mineral_gather_amount = extractInt("mineral_gather_amount", 8);
    g_Config.gas_gather_amount = extractInt("gas_gather_amount", 8);
    g_Config.global_build_speed_percent = extractInt("global_build_speed_percent", 100);
    g_Config.start_minerals = extractInt("start_minerals", 50);
    g_Config.start_gas = extractInt("start_gas", 0);
    g_Config.ai_aggression = extractInt("aggression", 50);
    g_Config.ai_use_counter_units = extractBool("use_counter_units", true);
}

void ApplyEnginePatches() {
    const uintptr_t supplyArrays[3] = {
        BW1161::ADDR_SUPPLY_MAX_ZERG,
        BW1161::ADDR_SUPPLY_MAX_TERR,
        BW1161::ADDR_SUPPLY_MAX_PROT
    };
    uint32_t targetCap = static_cast<uint32_t>(g_Config.max_supply * 2);
    for (uintptr_t addr : supplyArrays) {
        DWORD oldProtect = 0;
        uint32_t* arr = reinterpret_cast<uint32_t*>(addr);
        if (VirtualProtect(arr, sizeof(uint32_t) * 12, PAGE_EXECUTE_READWRITE, &oldProtect)) {
            for (int p = 0; p < 12; ++p) {
                arr[p] = targetCap;
            }
            VirtualProtect(arr, sizeof(uint32_t) * 12, oldProtect, &oldProtect);
        }
    }
}

void SafeIssueOrder(uintptr_t unitPtr, uint8_t orderId, uintptr_t targetPtr) {
    typedef void (__thiscall *OrderTo_t)(void* thisUnit, uint8_t order, void* target);
    OrderTo_t fnOrderTo = reinterpret_cast<OrderTo_t>(BW1161::ADDR_ORDER_TO_FUNC);
    __try {
        fnOrderTo(reinterpret_cast<void*>(unitPtr), orderId, reinterpret_cast<void*>(targetPtr));
    } __except (EXCEPTION_EXECUTE_HANDLER) {
    }
}

struct MineralNode {
    uintptr_t ptr;
    int x;
    int y;
};

void ProcessActiveUnitsTick() {
    uintptr_t head = *reinterpret_cast<uintptr_t*>(BW1161::ADDR_FIRST_ACTIVE_UNIT);
    std::vector<MineralNode> minerals;
    if (g_Config.auto_worker_mine) {
        uintptr_t scan = head;
        int count = 0;
        while (scan != 0 && count < 1700) {
            uint8_t* raw = reinterpret_cast<uint8_t*>(scan);
            uint16_t uType = *reinterpret_cast<uint16_t*>(raw + BW1161::OFF_CUNIT_UNIT_TYPE);
            if (uType == 176 || uType == 177 || uType == 178) {
                int x = *reinterpret_cast<uint16_t*>(raw + BW1161::OFF_CUNIT_POS_X);
                int y = *reinterpret_cast<uint16_t*>(raw + BW1161::OFF_CUNIT_POS_Y);
                minerals.push_back({ scan, x, y });
            }
            scan = *reinterpret_cast<uintptr_t*>(raw + BW1161::OFF_CUNIT_NEXT);
            ++count;
        }
    }

    uintptr_t unitPtr = head;
    int safetyCounter = 0;
    while (unitPtr != 0 && safetyCounter < 1700) {
        uint8_t* raw = reinterpret_cast<uint8_t*>(unitPtr);
        uint16_t* remainTime = reinterpret_cast<uint16_t*>(raw + BW1161::OFF_CUNIT_REMAIN_TIME);

        if (g_Config.global_build_speed_percent > 100 && *remainTime > 2) {
            uint16_t accel = static_cast<uint16_t>((g_Config.global_build_speed_percent - 100) / 50);
            if (*remainTime > accel) {
                *remainTime -= accel;
            }
        }

        if (g_Config.auto_worker_mine && !minerals.empty()) {
            uint16_t uType = *reinterpret_cast<uint16_t*>(raw + BW1161::OFF_CUNIT_UNIT_TYPE);
            uint8_t playerId = *(raw + BW1161::OFF_CUNIT_PLAYER_ID);
            uint8_t orderId = *(raw + BW1161::OFF_CUNIT_ORDER_ID);
            uint32_t status = *reinterpret_cast<uint32_t*>(raw + BW1161::OFF_CUNIT_STATUS_FLAGS);
            bool isWorker = (uType == 7 || uType == 41 || uType == 64);
            bool isIdle = (orderId == 3 || orderId == 10);
            if (isWorker && playerId < 8 && (status & 0x01) != 0 && isIdle) {
                int wx = *reinterpret_cast<uint16_t*>(raw + BW1161::OFF_CUNIT_POS_X);
                int wy = *reinterpret_cast<uint16_t*>(raw + BW1161::OFF_CUNIT_POS_Y);
                uintptr_t bestMin = 0;
                int bestDistSq = 320 * 320;
                for (const auto& m : minerals) {
                    int dx = m.x - wx;
                    int dy = m.y - wy;
                    int dSq = dx * dx + dy * dy;
                    if (dSq < bestDistSq) {
                        bestDistSq = dSq;
                        bestMin = m.ptr;
                    }
                }
                if (bestMin != 0) {
                    SafeIssueOrder(unitPtr, 81, bestMin);
                }
            }
        }

        unitPtr = *reinterpret_cast<uintptr_t*>(raw + BW1161::OFF_CUNIT_NEXT);
        ++safetyCounter;
    }
}

DWORD WINAPI EngineHookThread(LPVOID) {
    LoadRuntimeConfig();
    ApplyEnginePatches();

    bool gameInitialized = false;
    uint32_t lastElapsed = 0;

    while (g_Running) {
        uint8_t isInGame = *reinterpret_cast<uint8_t*>(BW1161::ADDR_IS_INGAME);
        if (isInGame == 1) {
            if (!gameInitialized) {
                gameInitialized = true;
                uint32_t* minerals = reinterpret_cast<uint32_t*>(BW1161::ADDR_MINERALS);
                uint32_t* gas = reinterpret_cast<uint32_t*>(BW1161::ADDR_GAS);
                for (int p = 0; p < 8; ++p) {
                    minerals[p] = static_cast<uint32_t>(g_Config.start_minerals);
                    gas[p] = static_cast<uint32_t>(g_Config.start_gas);
                }
            }
            ApplyEnginePatches();
            uint32_t curElapsed = *reinterpret_cast<uint32_t*>(BW1161::ADDR_ELAPSED_TIME);
            if (curElapsed != lastElapsed) {
                lastElapsed = curElapsed;
                ProcessActiveUnitsTick();
            }
        } else {
            gameInitialized = false;
        }
        Sleep(30);
    }
    return 0;
}

BOOL APIENTRY DllMain(HMODULE hModule, DWORD ul_reason_for_call, LPVOID) {
    if (ul_reason_for_call == DLL_PROCESS_ATTACH) {
        DisableThreadLibraryCalls(hModule);
        InstallStormIATHook();
        CreateThread(nullptr, 0, EngineHookThread, nullptr, 0, nullptr);
    } else if (ul_reason_for_call == DLL_PROCESS_DETACH) {
        g_Running = false;
    }
    return TRUE;
}
