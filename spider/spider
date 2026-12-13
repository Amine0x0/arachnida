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
        self.visited: set[str] = set()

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
            description='web crawler content extractor',
            usage="%(prog)s [options]"
        )
        if (len(sys.argv) == 1):
            parser.print_help(sys.stderr)
            sys.exit(1)
        
        parser.add_argument("-u", "--url", required=True)
        parser.add_argument("-r", "--recursive", action='store_true', help='recursive download')
        parser.add_argument("-l", "--depth", type=int, default=None, help="Max depth")
        parser.add_argument("-p", "--path", default="./data/", help="Save Directory")

        self.args = parser.parse_args()
        return True

    def ping_website(self, url: str)-> str | None:
            localargs = self.args
            self.logme("pinging the url...")
            try:
                resp = requests.get(url, timeout=10)
                if len(resp.text) > 0:
                    return resp.text
            except requests.exceptions.RequestException:
                self.logme("cannot connect to target url: {}".format(url), logging.ERROR)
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

    def pingprettify(self, url: str)->str:
        rawHTML = self.ping_website(url)
        if rawHTML is None:
            self.logme("the requested url returned nothing")
            return None
        soup = BeautifulSoup(rawHTML, "html.parser")
        return soup.prettify()
    
    def dumpdata(self, url: str):
        if not self.args.path:
            return
        os.makedirs(self.args.path, exist_ok=True)
        parsed_url = urlparse(url)
        filename = os.path.basename(parsed_url.path)
        if not filename:
            filename = "downloaded_image.png"
        filepath = os.path.join(self.args.path, filename)
        with requests.get(url, stream=True) as stream:
            stream.raise_for_status()
            with open(filepath, "wb") as f:
                for chunk in stream.iter_content(chunk_size=8192):
                    f.write(chunk)

    def crawl(self, urls: list[str], extensions: list[str], iterations: int)->None:
        if not urls:
            return
        if not iterations:
            return

        next_links: list[str] = []
        for url in urls:
            if url in self.visited:
                continue
            self.visited.add(url)

            pretty_html = self.pingprettify(url)
            if not pretty_html:
                continue

            htmlparser = myHtmlParser(url, extensions)
            htmlparser.feed(pretty_html)
            htmlparser.close()

            print("direct images:")
            for imageurl in htmlparser.images:
                self.dumpdata(imageurl)
                print(imageurl)

            print("direct urls:")
            for linkurl in htmlparser.links:
                if linkurl not in self.visited:
                    print(linkurl)
                    next_links.append(linkurl)
        return self.crawl(next_links, extensions, iterations - 1)
            
    def run(self):
        if self.args is None:
            return
        target_extensions = [".jpg", ".jpeg", ".png", ".gif", ".bmp"]
        if (self.args.recursive):
            depth = 5 if self.args.depth is None else self.args.depth
            if (depth < 0):
                self.crawl([self.args.url], target_extensions, 0)
                return
            self.crawl([self.args.url], target_extensions, depth)
        return 

def main()->StatusCode:
    ctx = Spider()
    try:
        ctx.parse_arguments()
        ctx.run()
        return exitcode_def
    finally:
        print("bye bye :v")

if __name__ == "__main__":
    c = main()
    sys.exit(c)