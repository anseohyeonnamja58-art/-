import os
import ctypes
from typing import List, Optional

TARGET_ARCHIVE_FILES = [
    "arr\\units.dat",
    "arr\\weapons.dat",
    "arr\\upgrades.dat",
    "arr\\techdata.dat",
    "arr\\flingy.dat",
    "arr\\sprites.dat",
    "arr\\images.dat",
    "arr\\sfxdata.dat",
    "arr\\portdata.dat",
    "arr\\orders.dat",
    "rez\\stat_txt.tbl",
]


class MpqBridge:
    def __init__(self, search_dir: str = "."):
        self.storm_dll = self._load_stormlib(search_dir)

    def _load_stormlib(self, search_dir: str) -> Optional[ctypes.WinDLL]:
        if os.name != "nt":
            return None
        for dll_name in ("StormLib.dll", "StormLib32.dll"):
            candidate = os.path.join(search_dir, dll_name)
            if os.path.isfile(candidate):
                try:
                    return ctypes.WinDLL(candidate)
                except OSError:
                    pass
        return None

    def extract_from_game_folder(self, game_dir: str, out_dir: str) -> List[str]:
        extracted: List[str] = []
        os.makedirs(os.path.join(out_dir, "arr"), exist_ok=True)
        os.makedirs(os.path.join(out_dir, "rez"), exist_ok=True)

        for rel in TARGET_ARCHIVE_FILES:
            norm_rel = rel.replace("\\", os.sep)
            src = os.path.join(game_dir, norm_rel)
            if os.path.isfile(src):
                dst = os.path.join(out_dir, norm_rel)
                with open(src, "rb") as f_in, open(dst, "wb") as f_out:
                    f_out.write(f_in.read())
                extracted.append(norm_rel)

        if self.storm_dll is not None:
            for mpq_name in ("StarDat.mpq", "BrooDat.mpq", "Patch_rt.mpq"):
                mpq_path = os.path.join(game_dir, mpq_name)
                if not os.path.isfile(mpq_path):
                    continue
                h_mpq = ctypes.c_void_p()
                if self.storm_dll.SFileOpenArchive(mpq_path.encode("mbcs"), 0, 0x00000100, ctypes.byref(h_mpq)):
                    for rel in TARGET_ARCHIVE_FILES:
                        norm_rel = rel.replace("\\", os.sep)
                        dst = os.path.join(out_dir, norm_rel)
                        if self.storm_dll.SFileExtractFile(h_mpq, rel.encode("ascii"), dst.encode("mbcs"), 0):
                            if norm_rel not in extracted:
                                extracted.append(norm_rel)
                    self.storm_dll.SFileCloseArchive(h_mpq)

        return extracted

    def pack_mod_mpq(self, build_dir: str, output_mpq: str) -> bool:
        if self.storm_dll is None:
            return False
        if os.path.exists(output_mpq):
            os.remove(output_mpq)
        h_mpq = ctypes.c_void_p()
        if not self.storm_dll.SFileCreateArchive(output_mpq.encode("mbcs"), 0x00000002, 256, ctypes.byref(h_mpq)):
            return False
        for root, _, files in os.walk(build_dir):
            for fname in files:
                full_path = os.path.join(root, fname)
                rel_path = os.path.relpath(full_path, build_dir).replace("/", "\\")
                if rel_path.endswith(".mpq"):
                    continue
                self.storm_dll.SFileAddFileEx(h_mpq, full_path.encode("mbcs"), rel_path.encode("ascii"), 0x00000200, 0x00000002, 0x00000002)
        self.storm_dll.SFileCloseArchive(h_mpq)
        return True
