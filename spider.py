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
from html.parser import HTMLParser
import signal
from urllib.parse import urljoin, urlparse

StatusCode = NewType("StatusCode", int)
exitcode_def: StatusCode = 0
program_name = "SPIDER"

class myHtmlParser(HTMLParser):

    def __init__(self, baseUrl: str, extensions: tuple[str, ...]) -> None:
        super().__init__()
        self.baseUrl = baseUrl
        self.extensions: tuple[str, ...] = tuple(
            ext.lower() for ext in extensions
        )
        self.images: list[str] = []
        self.links: list[str] = []

    def _has_valid_extension(self, url: str)->bool:
        path = urlparse(url).path
        _, ext = os.path.splitext(path)
        return ext.lower() in self.extensions

    def handle_starttag(
        self, tag: str, attrs: list[tuple[str, str | None]]
    ) -> None:
        attr_dir = dict(attrs)

        if tag == "img" and attr_dir.get("src"):
            raw_src = attr_dir["src"]
            if self._has_valid_extension(raw_src):
                full_url = urljoin(self.baseUrl, raw_src)
                self.images.append(full_url)

        elif tag == "a" and attr_dir.get("href"):
            raw_href = attr_dir["href"]
            if self._has_valid_extension(raw_href):
                self.images.append(urljoin(self.baseUrl, raw_href))
            else:
                self.links.append(urljoin(self.baseUrl, raw_href))
     
class Spider:   
    def __init__(self):
        self.args = None
        self.hostproc = None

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

    def hostlocalHTML(self)->subprocess.Popen:
        filepath = Path("output.html")
        if filepath.is_file():
            proc = subprocess.Popen(["python3", "-m", "http.server", "6767"])
            self.logme("peeker hosted at localhost:6767")

        return proc
    
    def run(self):
        target_extensions = [".jpg", ".jpeg", ".png", ".gif", ".bmp"]
        rawHTML= self.ping_website()
        if (rawHTML == None):
            self.logme("the requested url returned nothing")
            return
        soup = BeautifulSoup(rawHTML, 'html.parser')
        prettyHtml = soup.prettify()
        # if self.exportHTML(prettyHtml, "output.html"):
        #    self.hostproc = self.hostlocalHTML()
        # self.logme(f"killing process: {self.hostproc.pid}")
        htmlparser = myHtmlParser(self.args.url, target_extensions)
        htmlparser.feed(prettyHtml)
        print("direct images:")
        for imageurl in htmlparser.images:
            print(imageurl)

        print("images in URL:")
        for imageurl in htmlparser.links:
            print(imageurl)

        # os.kill(self.hostproc.pid, signal.SIGKILL) 
        return 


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