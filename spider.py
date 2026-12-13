#!/usr/bin/env python3

from typing import NewType
import sys
import logging
import argparse

StatusCode = NewType("StatusCode", int)
exitcode_def: StatusCode = 0
program_name = "SPIDER"

class ProgramCtx:
    def __init__(self):
        self.args = None

    def logme(self, msg: str, level: int = logging.WARNING):
            match level:
                case logging.WARNING:
                      logging.warning(f" [{program_name}]: {msg}")
                case logging.ERROR:
                      logging.error(f" [{program_name}]: {msg}")                      
                case _:
                      print(f" [{program_name}]: {msg}")
            return

    def parse_arguments(self):

        parser = argparse.ArgumentParser(
            prog='spider',
            description='image extractor from url',
            usage="%(prog)s [options]"
        )
        if (len(sys.argv) == 1):
            parser.print_help(sys.stderr)
            return
        
        parser.add_argument("-u", "--url")
        parser.add_argument("-r", "--recursive", action='store_true', help='recursive download')
        parser.add_argument("-l", "--depth", type=int, default=None, help="Max depth")
        parser.add_argument("-p", "--path", default="./data/", help="Save Directory")

        self.args = parser.parse_args()

    def run(self):
        pass
         
def main()->StatusCode:
    ctx = ProgramCtx()
    ctx.parse_arguments()
    ctx.run()
    return exitcode_def

if __name__ == "__main__":
    c = main()
    sys.exit(c)