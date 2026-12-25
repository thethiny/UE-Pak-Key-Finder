import os
from typing import List, Optional, Tuple

from proper.Games import GAMES
from utils import parse_pattern, pattern_matches, uint16_from_bytes, uint32_from_bytes


class PakKeyFinder:
    IMAGE_SCN_MEM_EXECUTE = 0x20000000
    SECTION_HEADER_SIZE = 40  # 0x28
    MAX_HITS = 16

    def __init__(self, exe_path: str):
        if not os.path.isfile(exe_path):
            raise ValueError(f"{exe_path} isn't there")

        self.exe_path = exe_path
        with open(exe_path, "rb") as f:
            self._data = f.read()
        self._sections = self.code_sections()

    def code_sections(self) -> List[Tuple[int, int]]:
        # Section names can be scrambled so look for the execute flag
        data = self._data
        if data[:2] != b"MZ":
            raise ValueError(f"Not an exe")

        pe = uint32_from_bytes(data, 0x3C)
        if data[pe:pe + 4] != b"PE\0\0":
            raise ValueError(f"Not an exe")

        section_count = uint16_from_bytes(data, pe + 6)
        optional_size = uint16_from_bytes(data, pe + 20)
        table = pe + 24 + optional_size

        sections = []
        for i in range(section_count):
            at = table + i * self.SECTION_HEADER_SIZE
            raw_size = uint32_from_bytes(data, at + 16)
            raw_offset = uint32_from_bytes(data, at + 20)
            flags = uint32_from_bytes(data, at + 36)
            if flags & self.IMAGE_SCN_MEM_EXECUTE and raw_offset < len(data):
                sections.append((raw_offset, min(raw_offset + raw_size, len(data))))
        return sections

    def find_pattern(self, pattern: str) -> List[bytes]:
        values = parse_pattern(pattern)

        first = 0
        while values[first] == -1:
            first += 1
        last = first
        while last < len(values) and values[last] != -1:
            last += 1
        anchor = bytes(values[first:last])

        hits = []
        for start, end in self._sections:
            at = self._data.find(anchor, start, end)
            while at != -1 and len(hits) < self.MAX_HITS:
                offset = at - first
                if offset >= start and offset + len(values) <= end and pattern_matches(self._data, offset, values):
                    hits.append(self._data[offset:offset + len(values)])
                at = self._data.find(anchor, at + 1, end)
        return hits

    def pick_games(self, game_name: Optional[str] = None) -> list:
        if game_name:
            games = [g for g in GAMES if g.TITLE.lower() == game_name.lower()]
            if not games:
                raise ValueError(f"{game_name} isn't supported")
            return games

        exe_name = os.path.basename(self.exe_path).lower()
        games = [g for g in GAMES if exe_name in [e.lower() for e in g.EXES]]
        return games or GAMES

    def find_keys(self, game_name: Optional[str] = None):
        for game in self.pick_games(game_name):
            hits = [self.find_pattern(p) for p in game.PATTERNS]
            if [] in hits:
                continue

            keys = game.build_keys(hits)
            if keys:
                return game, keys

        raise ValueError(f"Couldn't find the key in {os.path.basename(self.exe_path)}")
