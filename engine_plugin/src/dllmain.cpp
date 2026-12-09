#include <windows.h>
#include <cstdio>
#include <fstream>
#include <string>
#include "../include/bw_1161_offsets.h"

struct EngineConfig {
    int max_supply = 200;
    int max_selection_limit = 12;
    int production_queue_size = 5;
    bool multi_building_production = false;
    bool auto_worker_mine = false;
    bool auto_production = false;
    int start_minerals = 50;
    int start_gas = 0;
};

static EngineConfig g_Config;
static bool g_Running = true;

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
        return content.find("true", colon) < content.find(",", colon);
    };

    g_Config.max_supply = extractInt("max_supply", 200);
    g_Config.max_selection_limit = extractInt("max_selection_limit", 12);
    g_Config.production_queue_size = extractInt("production_queue_size", 5);
    g_Config.multi_building_production = extractBool("multi_building_production", false);
    g_Config.auto_worker_mine = extractBool("auto_worker_mine", false);
    g_Config.auto_production = extractBool("auto_production", false);
    g_Config.start_minerals = extractInt("start_minerals", 50);
    g_Config.start_gas = extractInt("start_gas", 0);
}

void ApplyEnginePatches() {
    DWORD oldProtect = 0;
    uint32_t* supplyCapPtr = reinterpret_cast<uint32_t*>(BW1161::ADDR_HARD_SUPPLY_CAP);
    if (VirtualProtect(supplyCapPtr, sizeof(uint32_t), PAGE_EXECUTE_READWRITE, &oldProtect)) {
        *supplyCapPtr = static_cast<uint32_t>(g_Config.max_supply * 2);
        VirtualProtect(supplyCapPtr, sizeof(uint32_t), oldProtect, &oldProtect);
    }
}

DWORD WINAPI EngineHookThread(LPVOID) {
    LoadRuntimeConfig();
    ApplyEnginePatches();

    bool gameInitialized = false;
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
        } else {
            gameInitialized = false;
        }
        Sleep(50);
    }
    return 0;
}

BOOL APIENTRY DllMain(HMODULE hModule, DWORD ul_reason_for_call, LPVOID) {
    if (ul_reason_for_call == DLL_PROCESS_ATTACH) {
        DisableThreadLibraryCalls(hModule);
        CreateThread(nullptr, 0, EngineHookThread, nullptr, 0, nullptr);
    } else if (ul_reason_for_call == DLL_PROCESS_DETACH) {
        g_Running = false;
    }
    return TRUE;
}
