#!/usr/bin/env python3

from typing import NewType
import sys
import logging
import argparse
import requests
from bs4 import BeautifulSoup
import subprocess
import os
from pathlib import Path

StatusCode = NewType("StatusCode", int)
exitcode_def: StatusCode = 0
program_name = "SPIDER"

class Spider:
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

    def parse_arguments(self)->bool:

        parser = argparse.ArgumentParser(
            prog='spider',
            description='image extractor from url',
            usage="%(prog)s [options]"
        )
        if (len(sys.argv) == 1):
            parser.print_help(sys.stderr)
            return
        
        parser.add_argument("-u", "--url", required=True)
        parser.add_argument("-r", "--recursive", action='store_true', help='recursive download')
        parser.add_argument("-l", "--depth", type=int, default=None, help="Max depth")
        parser.add_argument("-p", "--path", default="./data/", help="Save Directory")

        self.args = parser.parse_args()

    def ping_website(self)-> str | None:
            localargs = self.args
            self.logme("pinging the url...")
            try:
                resp = requests.get(self.args.url, timeout=10)
                if len(resp.text) > 0:
                    return resp.text
            except requests.exceptions.RequestException:
                self.logme("cannot connect to target url: {}".format(self.args.url), logging.ERROR)
            except AttributeError:
                self.logme("attribute error.", logging.ERROR)
            return None
    
    def exportHTML(self, content: str ,filepath: str)->bool:
        try:
            with open(filepath, "w", encoding="utf-8") as handle:
                if handle.writable() == True:
                    handle.write(content)
                if not handle.closed:
                    handle.close()
                return True
        except:
            self.logme("cannot export to html", logging.ERROR)
            return False

    def hostlocalHTML(self):
        filepath = Path("output.html")
        if filepath.is_file():
            subprocess.run(["python3", "-m", "http.server", "6767"])
            self.logme("peeker hosted at localhost:6767")
        return
    
    def run(self):
        target_extensions = [".jpg", ".jpeg", ".png", ".gif", ".bmp"]
        rawHTML= self.ping_website()
        if (rawHTML == None):
            self.logme("the requested url returned nothing")
            return
        soup = BeautifulSoup(rawHTML, 'html.parser')
        prettyHtml = soup.prettify()
        if self.exportHTML(prettyHtml, "output.html"):
            self.hostlocalHTML()
        

def main()->StatusCode:
    ctx = Spider()
    try:
        ctx.parse_arguments()
        ctx.run()
        return exitcode_def
    except:
        ctx.logme("something went wrong", logging.ERROR)
    finally:
        print("bye bye :v")

if __name__ == "__main__":
    c = main()
    sys.exit(c)