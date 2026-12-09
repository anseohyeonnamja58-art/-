#pragma once
#include <cstdint>

namespace BW1161 {
    constexpr uintptr_t ADDR_ELAPSED_TIME      = 0x0057F23C;
    constexpr uintptr_t ADDR_IS_INGAME         = 0x006D11EC;
    constexpr uintptr_t ADDR_MINERALS          = 0x0057F0F0;
    constexpr uintptr_t ADDR_GAS               = 0x0057F120;
    constexpr uintptr_t ADDR_SUPPLY_USED_ZERG  = 0x00582144;
    constexpr uintptr_t ADDR_SUPPLY_MAX_ZERG   = 0x00582174;
    constexpr uintptr_t ADDR_SUPPLY_USED_TERR  = 0x005821D4;
    constexpr uintptr_t ADDR_SUPPLY_MAX_TERR   = 0x00582204;
    constexpr uintptr_t ADDR_SUPPLY_USED_PROT  = 0x00582264;
    constexpr uintptr_t ADDR_SUPPLY_MAX_PROT   = 0x00582294;
    constexpr uintptr_t ADDR_HARD_SUPPLY_CAP   = 0x005822C4;
    constexpr uintptr_t ADDR_UNIT_NODE_TABLE   = 0x0059CCA8;
    constexpr size_t    CUNIT_STRUCT_SIZE      = 336;
    constexpr size_t    MAX_ACTIVE_UNITS       = 1700;
    constexpr uintptr_t ADDR_CLIENT_SELECTION  = 0x006284B8;
}
