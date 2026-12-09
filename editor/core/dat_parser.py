import struct
from typing import Dict, List, Tuple
from .dat_definitions import (
    UNITS_DAT_LAYOUT,
    WEAPONS_DAT_LAYOUT,
    UPGRADES_DAT_LAYOUT,
    TECHDATA_DAT_LAYOUT,
    FLINGY_DAT_LAYOUT,
    SPRITES_DAT_LAYOUT,
    IMAGES_DAT_LAYOUT,
    SFXDATA_DAT_LAYOUT,
    PORTDATA_DAT_LAYOUT,
    ORDERS_DAT_LAYOUT,
)

FORMAT_SIZES = {"B": 1, "H": 2, "I": 4}


class BinaryDatHandler:
    def __init__(self, layout: List[Tuple[str, str, int, str]]):
        self.layout = layout
        self.expected_size = sum(count * FORMAT_SIZES[fmt] for _, _, count, fmt in layout)

    def create_blank(self) -> Dict[str, List[int]]:
        return {key: [0] * count for key, _, count, _ in self.layout}

    def parse(self, raw_bytes: bytes) -> Dict[str, List[int]]:
        if len(raw_bytes) != self.expected_size:
            raise ValueError(f"바이너리 크기 불일치: 예상 {self.expected_size}B, 실제 {len(raw_bytes)}B")
        result: Dict[str, List[int]] = {}
        offset = 0
        for key, _, count, fmt in self.layout:
            byte_len = count * FORMAT_SIZES[fmt]
            values = list(struct.unpack_from(f"<{count}{fmt}", raw_bytes, offset))
            result[key] = values
            offset += byte_len
        return result

    def serialize(self, data: Dict[str, List[int]]) -> bytes:
        chunks: List[bytes] = []
        for key, _, count, fmt in self.layout:
            values = data.get(key, [0] * count)
            if len(values) != count:
                raise ValueError(f"필드 '{key}' 길이 불일치: 예상 {count}, 실제 {len(values)}")
            max_val = (1 << (8 * FORMAT_SIZES[fmt])) - 1
            clamped = [max(0, min(max_val, int(v))) for v in values]
            chunks.append(struct.pack(f"<{count}{fmt}", *clamped))
        return b"".join(chunks)


class TblHandler:
    @staticmethod
    def parse(raw_bytes: bytes) -> List[str]:
        if len(raw_bytes) < 2:
            return []
        count = struct.unpack_from("<H", raw_bytes, 0)[0]
        offsets = struct.unpack_from(f"<{count}H", raw_bytes, 2)
        strings: List[str] = []
        for i in range(count):
            start = offsets[i]
            end = raw_bytes.find(b"\x00", start)
            if end == -1:
                end = len(raw_bytes)
            raw_str = raw_bytes[start:end]
            try:
                decoded = raw_str.decode("cp949")
            except UnicodeDecodeError:
                decoded = raw_str.decode("latin1")
            strings.append(decoded)
        return strings

    @staticmethod
    def serialize(strings: List[str]) -> bytes:
        count = len(strings)
        header_size = 2 + count * 2
        encoded_list: List[bytes] = []
        offsets: List[int] = []
        cur_offset = header_size
        for s in strings:
            offsets.append(cur_offset)
            try:
                b = s.encode("cp949") + b"\x00"
            except UnicodeEncodeError:
                b = s.encode("utf-8", errors="replace") + b"\x00"
            encoded_list.append(b)
            cur_offset += len(b)
        header = struct.pack("<H", count) + struct.pack(f"<{count}H", *offsets)
        return header + b"".join(encoded_list)


UNITS_PARSER = BinaryDatHandler(UNITS_DAT_LAYOUT)
WEAPONS_PARSER = BinaryDatHandler(WEAPONS_DAT_LAYOUT)
UPGRADES_PARSER = BinaryDatHandler(UPGRADES_DAT_LAYOUT)
TECHDATA_PARSER = BinaryDatHandler(TECHDATA_DAT_LAYOUT)
FLINGY_PARSER = BinaryDatHandler(FLINGY_DAT_LAYOUT)
SPRITES_PARSER = BinaryDatHandler(SPRITES_DAT_LAYOUT)
IMAGES_PARSER = BinaryDatHandler(IMAGES_DAT_LAYOUT)
SFXDATA_PARSER = BinaryDatHandler(SFXDATA_DAT_LAYOUT)
PORTDATA_PARSER = BinaryDatHandler(PORTDATA_DAT_LAYOUT)
ORDERS_PARSER = BinaryDatHandler(ORDERS_DAT_LAYOUT)

ALL_DAT_PARSERS = {
    "units.dat": (UNITS_PARSER, "units_data"),
    "weapons.dat": (WEAPONS_PARSER, "weapons_data"),
    "upgrades.dat": (UPGRADES_PARSER, "upgrades_data"),
    "techdata.dat": (TECHDATA_PARSER, "techdata_data"),
    "flingy.dat": (FLINGY_PARSER, "flingy_data"),
    "sprites.dat": (SPRITES_PARSER, "sprites_data"),
    "images.dat": (IMAGES_PARSER, "images_data"),
    "sfxdata.dat": (SFXDATA_PARSER, "sfxdata_data"),
    "portdata.dat": (PORTDATA_PARSER, "portdata_data"),
    "orders.dat": (ORDERS_PARSER, "orders_data"),
}
