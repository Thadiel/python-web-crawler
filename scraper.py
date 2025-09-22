import re
from bs4 import BeautifulSoup
from urllib.parse import urlparse
from urllib.parse import urldefrag

def scraper(url, resp):
    links = extract_next_links(url, resp)
    returned_list = [link for link in links if is_valid(link)]
    return returned_list

def find_word_count(url, resp, word_frequency):
    if (resp.status != 200):
        return ("", 0, word_frequency)
    stop_words = {"&", "-", "→", "0", "1", "2", "3", "|", "_", "a", "about", "above", "after", "again", "against", "all", "am", "an", "and", "any", "are", "aren't", "as", "at", "be", \
                  "=", ",", ".", "been", "before", "being", "below", "between", "both", "but", "by", "can't", "cannot", "could", "couldn't", "did", "didn't", "do", "does", "doesn't", \
                  "because", "doing", "don't", "down", "during", "each", "few", "for", "from", "further", "had", "hadn't", "has", "hasn't", "have", "haven't", "having", "he", "he'd",\
                  "4", "5", "he'll", "he's", "her", "here", "here's", "hers", "herself", "him", "himself", "his", "how", "how's", "i", "i'd", "i'll", "i'm", "i've", \
                  "if", "in", "into", "is", "isn't", "it", "it's", "its", "itself", "let's", "me", "more", "most", "mustn't", "my", "myself", "no", "nor", \
                  "not", "of", "off", "on", "once", "only", "or", "other", "ought", "our", "ours", "ourselves", "out", "over", "own", "same", "shan't", "she", \
                  "she'd", "she'll", "she's", "should", "shouldn't", "so", "some", "such", "than", "that", "that's", "the", "their", "theirs", "them", "themselves", \
                  "then", "there", "there's", "these", "they", "they'd", "they'll", "they're", "they've", "this", "those", "through", "to", "too" "under" "until", \
                  "up", "very", "was", "wasn't", "we", "we'd", "we'll", "we're", "we've", "were", "weren't", "what", "what's", "when", "when's", "where", "where's" \
                  "which", "while", "who", "who's", "whom", "why", "why's", "with", "won't", "would", "wouldn't", "you", "you'd", "you'll", "you're", "you've", \
                  "your", "yours", "yourself", "yourselves"}
    soup = BeautifulSoup(resp.raw_response.content, 'html.parser')
    word_count = 0
    for string in soup.stripped_strings:
        for word in string.split():
            word_count += 1
            if word.lower() not in stop_words:
                if word not in word_frequency:
                    word_frequency[word] = 1
                else:
                    word_frequency[word] += 1
    return (url, word_count, word_frequency)
    
def extract_next_links(url, resp):
    # Implementation required.
    # url: the URL that was used to get the page
    # resp.url: the actual url of the page
    # resp.status: the status code returned by the server. 200 is OK, you got the page. Other numbers mean that there was some kind of problem.
    # resp.error: when status is not 200, you can check the error here, if needed.
    # resp.raw_response: this is where the page actually is. More specifically, the raw_response has two parts:
    #         resp.raw_response.url: the url, again
    #         resp.raw_response.content: the content of the page!
    # Return a list with the hyperlinks (as strings) scrapped from resp.raw_response.content
    hyperlinks = []
    if (resp.status != 200):
        return list()
    soup = BeautifulSoup(resp.raw_response.content, 'html.parser')
    for link in soup.find_all('a'):
        hyperlinks.append(urldefrag(link.get('href'))[0])
    return hyperlinks

def is_valid(url):
    # Decide whether to crawl this url or not. 
    # If you decide to crawl it, return True; otherwise return False.
    # There a  already some conditions that return False.
    try:
        parsed = urlparse(url)
        if parsed.scheme not in set(["http", "https"]):
            return False
        elif (  ".ics.uci.edu" not in parsed.netloc and ".cs.uci.edu" not in parsed.netloc \
              and  ".informatics.uci.edu" not in parsed.netloc and ".stat.uci.edu" not in parsed.netloc \
              and  "today.uci.edu" not in parsed.netloc ):
            return False
        if ("today.uci.edu" in parsed.netloc and "/department/information_computer_sciences" not in parsed.path):
            return False
        if (re.match(r".*replytocom=\d*$", parsed.query)):
            return False
        if (re.match(r".*\d\d\d\d-\d\d-\d\d/{0,1}$", parsed.path.lower())):
            return False
        if (re.match(r".*\d\d\d\d-\d\d-\d\d/{0,1}$", parsed.query.lower())):
            return False
        if (re.match(r"filter%5B", parsed.query)):
            return False
        if (re.match(r"/~eppstein.*", parsed.path.lower())):
            return False
        
        
        #elif parsed.path not in set([".ics.uci.edu", "www.cs.uci.edu", "www.informatics.uci.edu", "www.stat.uci.edu", "today.uci.edu" ]):
        #    return False
        return not re.match(
            r".*\.(css|js|bmp|gif|jpe?g|ico"
            + r"|png|tiff?|mid|mp2|mp3|mp4"
            + r"|wav|avi|mov|mpeg|ram|m4v|mkv|ogg|ogv|pdf"
            + r"|ps|eps|tex|ppt|pptx|doc|docx|xls|xlsx|names"
            + r"|data|dat|exe|bz2|tar|msi|bin|7z|psd|dmg|iso"
            + r"|epub|dll|cnf|tgz|sha1"
            + r"|thmx|mso|arff|rtf|jar|csv"
            + r"|rm|smil|wmv|swf|wma|zip|rar|gz)$", parsed.path.lower())

    except TypeError:
        print ("TypeError for ", parsed)
        raise
