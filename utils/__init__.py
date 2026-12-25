import struct
from typing import List


def key_to_hex(key: bytes) -> str:
    return "0x" + key.hex().upper()


def uint32_from_bytes(data: bytes, offset: int) -> int:
    return struct.unpack_from("<I", data, offset)[0]


def uint16_from_bytes(data: bytes, offset: int) -> int:
    return struct.unpack_from("<H", data, offset)[0]


def parse_pattern(pattern: str) -> List[int]:
    # "48 8D ? C7" -> [0x48, 0x8D, -1, 0xC7], -1 is any byte
    values = []
    for value in pattern.split():
        if "?" in value:
            values.append(-1)
        else:
            values.append(int(value, 16))
    return values


def pattern_matches(data: bytes, offset: int, pattern: List[int]) -> bool:
    if offset < 0 or offset + len(pattern) > len(data):
        return False

    for i in range(len(pattern)):
        if pattern[i] != -1 and data[offset + i] != pattern[i]:
            return False
    return True
