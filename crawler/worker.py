from threading import Thread

from inspect import getsource
from utils.download import download
from utils import get_logger
import scraper
import time
from urllib.parse import urlparse
import re

class Worker(Thread):
    def __init__(self, worker_id, config, frontier):
        self.logger = get_logger(f"Worker-{worker_id}", "Worker")
        self.config = config
        self.frontier = frontier
        # basic check for requests in scraper
        assert {getsource(scraper).find(req) for req in {"from requests import", "import requests"}} == {-1}, "Do not use requests from scraper.py"
        super().__init__(daemon=True)
        
    def run(self):
        unique_pages = set()
        max_words = 0
        longest_page = ""
        word_frequency = {}
        subdomains = {}
        while True:
            tbd_url = self.frontier.get_tbd_url()
            unique_pages.add(tbd_url)
            if not tbd_url:
                self.logger.info("Frontier is empty. Stopping Crawler.")
                break
            resp = download(tbd_url, self.config, self.logger)
            self.logger.info(
                f"Downloaded {tbd_url}, status <{resp.status}>, "
                f"using cache {self.config.cache_server}.")
            scraped_urls = scraper.scraper(tbd_url, resp)
            for scraped_url in scraped_urls:
                self.frontier.add_url(scraped_url)
                
            this_page, wordcount, word_frequency = scraper.find_word_count(tbd_url, resp, word_frequency)
            if (wordcount > max_words):
                max_words = wordcount
                longest_page = tbd_url
                
            self.frontier.mark_url_complete(tbd_url)
            time.sleep(self.config.time_delay)
            
        for url in unique_pages:
            if (url and re.match(r".*\.ics.uci.edu.*", url)):
                parsed = urlparse(url)
                if (parsed.netloc[0:4] != "www."):
                    if parsed.netloc not in subdomains:
                        subdomains[parsed.netloc] = 1
                    else:
                        subdomains[parsed.netloc] += 1
            
            
        sorted_frequency = sorted(word_frequency.items(), key = lambda x: x[1], reverse = True)
        sorted_subs = sorted(subdomains.keys(), key = lambda x: x.lower())
        print("There are "+ str(len(unique_pages)) + " unique pages")
        print("The longest page was "+ longest_page + " with " + str(max_words) + " words.")
        for i in range(70):
            print(sorted_frequency[i])
        for sub in sorted_subs:
            print(sub, subdomains[sub])
