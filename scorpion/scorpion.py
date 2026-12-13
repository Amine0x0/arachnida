#!/usr/bin/env python3

import argparse
import sys
from pathlib import Path
import os

TIFF_HEADERS = (bytes.fromhex("49 49 2a 00"), bytes.fromhex("4d 4d 00 2a"))
exifheader = bytes.fromhex("45 78 69 66 00 00")

class Scorpion:
    def __init__(self):
        self.args = None

    def extract_magic(self, content: bytes, offset: int)->bytes:
        print(content[0:offset].hex())
        return content

    def parse(self)->bool:
        parser = argparse.ArgumentParser(
            prog=__name__,
            description="EXIF metadata extractor",
            usage="./scorpion FILE1 [FILE2 ...]"
        )
        parser.add_argument("images", nargs="+", help="list of images to analyze")
        self.args = parser.parse_args()
        return True

    def jumptoexif(self, content: bytes) -> int:
        if content[:4] in (TIFF_HEADERS):
            return 0
        exif_marker = content.find(exifheader)
        if exif_marker != -1:
            tiff_offset = exif_marker + 6
            if content[tiff_offset : tiff_offset + 4] in (TIFF_HEADERS):
                return tiff_offset
        return -1

    def loadimage(self, path: str)->bytes | None:
        if (os.access(path, os.R_OK)):
            print(f"processing {path}")
            try:
                with open(path,"rb") as f:
                    content = f.read()
                    offset = self.jumptoexif(content)
                    if offset == -1:
                        print("EXIF block not found")
                        return None
                    print(f"exif found at offset [{offset}]")
                    magic = self.extract_magic(content[0:offset], offset)
                    if offset == -1:
                        return None

            except Exception as e:
                print(f"cannot open {path}: {e}")
                return None
        else:
            print("cannot process this file [{path}] do not exist")
            return None

    def run(self):
        print("running exif extrator")
        images: list[str] = self.args.images
        for image in images:
            self.loadimage(image)
        return 
    
success_exit = 0

def main()->int:
    s = Scorpion()
    s.parse()
    s.run()
    return success_exit    


if __name__ == "__main__":
    c = main()
    sys.exit(c)