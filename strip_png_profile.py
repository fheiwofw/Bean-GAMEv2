import struct
import sys
from pathlib import Path


class PngProfileStripper:
    SIGNATURE = b"\x89PNG\r\n\x1a\n"
    DROP = {b"iCCP"}

    def __init__(self, path):
        self.path = Path(path)

    def strip(self):
        data = self.path.read_bytes()
        if not data.startswith(self.SIGNATURE):
            return False
        out = bytearray(self.SIGNATURE)
        offset = len(self.SIGNATURE)
        changed = False
        while offset + 8 <= len(data):
            length = struct.unpack(">I", data[offset:offset + 4])[0]
            kind = data[offset + 4:offset + 8]
            end = offset + 12 + length
            if kind in self.DROP:
                changed = True
            else:
                out += data[offset:end]
            offset = end
        if changed:
            self.path.write_bytes(bytes(out))
        return changed


class PngFolder:
    def __init__(self, root):
        self.root = Path(root)

    def fix_all(self):
        return [path for path in sorted(self.root.rglob("*.png")) if PngProfileStripper(path).strip()]


if __name__ == "__main__":
    root = sys.argv[1] if len(sys.argv) > 1 else "."
    fixed = PngFolder(root).fix_all()
    for path in fixed:
        print(f"stripped {path}")
    print(f"{len(fixed)} file(s) fixed")