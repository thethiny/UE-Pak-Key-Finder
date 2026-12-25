from typing import List, Optional


class MK1:
    TITLE = "MK1"
    EXES = ["MK12.exe"]
    PATTERNS = [
        "48 8D 54 24 ? C7 04 24 ? ? ? ? C7 44 24 ? ? ? ? ? 33 C0 ? 49 3B C0 7D ? 0F B6 0A 48 FF CA",
        "C7 04 24 ? ? ? ? BA ? ? ? ? C7 44 24 ? ? ? ? ? 4C 8B C9 C7 44 24 ? ? ? ? ? C7 44 24 ? ? ? ? ? 33 C0 ? 41 3B D0 7D ? 0F B6 0C 04 FF C2 41 88 4C 01 ?",
        "C7 04 24 ? ? ? ? 4C 2B D9 C7 44 24 ? ? ? ? ? 49 C7 C2 ? ? ? ? 48 8D 41 ? 4C 2B D1 44 8B CA 41 B8 ? ? ? ? 45 3B C1 7D ? 41 0F B6 54 03 ? 41 FF C0 0F B6 CA 88 10 D0 E9",
    ]

    @classmethod
    def read_move(cls, code: bytes, at: int, slot: int, memory: bytearray) -> bool:
        if code[at] != 0xC7 or code[at + 2] != 0x24:
            return False

        if slot == 0 and code[at + 1] == 0x04:
            memory[0:4] = code[at + 3:at + 7]
            return True

        if slot != 0 and code[at + 1] == 0x44 and code[at + 3] == slot:
            memory[slot:slot + 4] = code[at + 4:at + 8]
            return True

        return False

    @classmethod
    def build_key(cls, first: bytes, second: bytes, third: bytes) -> Optional[bytes]:
        """The game builds the key from 3 functions"""
        key = bytearray(32)

        # 1st is copied in reverse from memory
        memory = bytearray(8)
        last = first[4]
        if last >= 8 or not cls.read_move(first, 5, 0, memory) or not cls.read_move(first, 12, 4, memory):
            return None
        for i in range(last + 1):
            key[i] = memory[last - i]

        memory = bytearray(8)
        start = third[28]
        if start + 8 > 32 or not cls.read_move(third, 0, 0, memory) or not cls.read_move(third, 10, 4, memory):
            return None
        key[start:start + 8] = memory

        # 2nd at the end, overwrites the 3rd
        memory = bytearray(16)
        start = second[57]
        if start + 16 > 32:
            return None
        for at, slot in [(0, 0), (12, 4), (23, 8), (31, 12)]:
            if not cls.read_move(second, at, slot, memory):
                return None
        key[start:start + 16] = memory

        key[25], key[31] = key[31], key[25]
        return bytes(key)

    @classmethod
    def build_keys(cls, hits: List[List[bytes]]) -> List[bytes]:
        keys = []
        for first in hits[0]:
            for second in hits[1]:
                for third in hits[2]:
                    key = cls.build_key(first, second, third)
                    if key and key not in keys:
                        keys.append(key)
        return keys
