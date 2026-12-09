import struct
from typing import Dict, List, Tuple
from .dat_definitions import (
    UNITS_DAT_LAYOUT,
    WEAPONS_DAT_LAYOUT,
    UPGRADES_DAT_LAYOUT,
    TECHDATA_DAT_LAYOUT,
)

FORMAT_SIZES = {"B": 1, "H": 2, "I": 4}


class BinaryDatHandler:
    def __init__(self, layout: List[Tuple[str, str, int, str]]):
        self.layout = layout
        self.expected_size = sum(
            count * FORMAT_SIZES[fmt] for _, _, count, fmt in layout
        )

    def parse(self, raw_bytes: bytes) -> Dict[str, List[int]]:
        if len(raw_bytes) != self.expected_size:
            raise ValueError(
                f"DAT 파일 크기 불일치: 예상 {self.expected_size} bytes, 실제 {len(raw_bytes)} bytes"
            )
        offset = 0
        parsed: Dict[str, List[int]] = {}
        for field_name, _, count, fmt in self.layout:
            byte_len = count * FORMAT_SIZES[fmt]
            values = list(struct.unpack_from(f"<{count}{fmt}", raw_bytes, offset))
            parsed[field_name] = values
            offset += byte_len
        return parsed

    def serialize(self, data: Dict[str, List[int]]) -> bytes:
        chunks = []
        for field_name, _, count, fmt in self.layout:
            values = data[field_name]
            if len(values) != count:
                raise ValueError(
                    f"필드 '{field_name}' 길이 오류: 예상 {count}, 실제 {len(values)}"
                )
            chunks.append(struct.pack(f"<{count}{fmt}", *values))
        return b"".join(chunks)

    def create_blank(self) -> Dict[str, List[int]]:
        return {field_name: [0] * count for field_name, _, count, _ in self.layout}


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
        offsets: List[int] = []
        body_chunks: List[bytes] = []
        current_offset = header_size

        for s in strings:
            offsets.append(current_offset)
            try:
                encoded = s.encode("cp949") + b"\x00"
            except UnicodeEncodeError:
                encoded = s.encode("utf-8", errors="replace") + b"\x00"
            body_chunks.append(encoded)
            current_offset += len(encoded)

        header = struct.pack("<H", count) + struct.pack(f"<{count}H", *offsets)
        return header + b"".join(body_chunks)


UNITS_PARSER = BinaryDatHandler(UNITS_DAT_LAYOUT)
WEAPONS_PARSER = BinaryDatHandler(WEAPONS_DAT_LAYOUT)
UPGRADES_PARSER = BinaryDatHandler(UPGRADES_DAT_LAYOUT)
TECHDATA_PARSER = BinaryDatHandler(TECHDATA_DAT_LAYOUT)
