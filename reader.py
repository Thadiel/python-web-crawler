import os, json, re, time, sys, math
from bs4 import BeautifulSoup
from nltk.stem.porter import *

def merge_dicts(index, partial):
    for key in partial:
        if key in index:
            for partial_info in partial[key]:
                for index_info in index[key]:
                    if index_info[0] == partial_info[0]:
                        index_info[1] += partial_info[1]
                        break
                    if (index_info[0] >= partial_info[0] ):
                        index[key].append(partial_info)
                        break
                else:
                    index[key].append(partial_info)
        else:
            index[key] = partial[key]

    return index

def build_index():
    partials = 1
    token_dict ={}
    url_dict = {}
    docID = 0
    tuples_size = 0
    pattern = re.compile("[A-Za-z0-9]+")
    stemmer = PorterStemmer()

    # Main part of function, iterates through all files in DEV, splitting into partial files once dictionary passes 50 mb
    for subdir in os.listdir('DEV'):
        print(subdir)
        for file in os.listdir('DEV\\'+subdir):
            if(sys.getsizeof(token_dict) + tuples_size >= 50000000):
                with open("partial"+str(partials) + ".txt", 'w') as partial_file:
                    partial_file.write(json.dumps(token_dict, sort_keys= True))
                token_dict = {}
                partials += 1
                tuples_size = 0
            docID += 1
            path = 'DEV\\'+subdir+'\\'
            f = open (path+file, encoding = "ascii")
            json_dict = json.loads(f.read())
            print(json_dict['url'])
            url_dict[docID] = json_dict['url']
            soup = BeautifulSoup(json_dict['content'], 'html.parser')
            word_list = [word for word in soup.stripped_strings]
            word_list = " ".join(word_list)
            word_list  = word_list.split()
            for wordi, word in enumerate(word_list):
                if(len(word) > 1 and re.match(pattern, word)):
                    if(stemmer.stem(word.lower()) in token_dict):
                        for index, tuple in enumerate(token_dict[stemmer.stem(word.lower())]):
                            if (tuple[0] == docID):
                                token_dict[stemmer.stem(word.lower())][index] = (docID, tuple[1]+1)
                                break
                        else:
                            token_dict[stemmer.stem(word.lower())].append( (docID, 1) )
                            tuples_size += sys.getsizeof((docID, 1))
                    else:
                        token_dict[stemmer.stem(word.lower())] = [(docID, 1)]
                        tuples_size += sys.getsizeof((docID, 1))
        #limit -= 1
        #if(limit == 0):
        #    break

    #Merges all partial files
    for i in range(1,partials):
        print(i)
        partial_name = "partial"+str(i) + ".txt"
        with open(partial_name) as partial_file:
            partial_dict = json.loads(partial_file.read())
            token_dict = merge_dicts(token_dict, partial_dict)

    #calculates tf-idf and adds to index for each term/doc
    term_n = len(token_dict)
    for key in token_dict:
        for index, list in enumerate(token_dict[key]):
            idf = math.log(term_n/len(token_dict[key]))
            tf = 1+math.log(list[1])
            tfidf = tf*idf
            token_dict[key][index] = [list[0],list[1], tfidf]

    #Makes every entry on a new line
    inverted_index = open("index.txt", "w")
    inverted_index.write('{')
    for key in sorted(token_dict):
        string = '"'+key+'": '+ str(token_dict[key]) 
        json.dump(string, inverted_index)
        inverted_index.write('\n')
    inverted_index.write('}')
    inverted_index.close()
    token_dict = {} 

    #makes index of the index with positions in file
    inverted_reader = open('index.txt')
    number = 1
    inverted_reader.seek(number)
    line = inverted_reader.readline()
    index_dict = {}
    while line:
        data = json.loads(line[:-1])
        start = data.index('"')
        end = data.index('\": ')
        index_dict[data[start+1:end]] = number
        number += len(line) + 1
        inverted_reader.seek(number)
        line = inverted_reader.readline()
        if (line == '}'):
            break
    index_index = open('indexindex.txt', 'w')
    index_index.write(json.dumps(index_dict))
    index_index.close()

    #Dump the url dictionary into its own file
    url_index = open("urls.txt", "w")
    url_index.write(json.dumps(url_dict))
    url_index.close()

def search_query(query, indexindex_dict):
    stemmer = PorterStemmer()
    lst = query.split()
    cosine = {}
    #good_docs = {}
    inverted_index = open("index.txt", "r")
    term_n = len(indexindex_dict)

    for word in lst:
        count = lst.count(word)
        if (stemmer.stem(word.lower()) not in indexindex_dict):
            print(word +" not found")
            continue
        """
        if (len(lst) > 1 and len(word) <= 2):
            print("skipped " + word)
            continue
        """
        word = stemmer.stem(word.lower())
        inverted_index.seek(indexindex_dict[word])
        #print(json.loads(inverted_index.readline()[:-1]))
        json_dict = ('{'+json.loads(inverted_index.readline()[:-1])+'}')
        word_data = json.loads(json_dict)
        #print (word)
        #print(word_data)
        #print(stemmer.stem(word.lower()))
        if (word not in word_data):
            #print(word +" not found")
            continue
        df = len(word_data[word])
        idf = math.log(term_n/df, 10)
        if (len(lst) > 1 and idf < 2):
            continue
        query_tf_idf = (1+math.log(count, 10))*idf
        for tuple in word_data[word]:
            #doc_tfidf = 1+math.log(tuple[1],10)*idf
            if tuple[0] in cosine:
                cosine[tuple[0]] += (query_tf_idf*tuple[2])/ (math.sqrt(math.pow(query_tf_idf, 2))*math.sqrt(math.pow(tuple[2], 2)))
                #good_docs[tuple[0]] = cosine[tuple[0]]
            else:
                cosine[tuple[0]] = (query_tf_idf*tuple[2])/ (math.sqrt(math.pow(query_tf_idf, 2))*math.sqrt(math.pow(tuple[2], 2)))
    #cosine = {}

    best_score = sorted(cosine.items(),key = lambda x: x[1], reverse = True)
    #best_score = sorted(good_docs.items(),key = lambda x: x[1], reverse = True)
    url_index = open("urls.txt", "r")
    url_dict = json.loads(url_index.read())
    url_index.close()
    for x in range(5):
        print(url_dict[str(best_score[x][0])])


if __name__ == "__main__":
    answer = input("Do you want to build the index(Y/N)")
    if answer == "Y":
        build_index()
        answer = "N"
    while answer != "N":
        answer = input("Do you want to build the index(Y/N)")
        if answer == "Y":
            build_index()
            break
    
    indexindex = open("indexindex.txt")
    indexindex_dict = json.loads(indexindex.read())
    indexindex.close()
    query = input("Enter your query('Q' to exit): ")
    while (query != 'Q'):
        start_time = time.time()
        search_query(query, indexindex_dict)
        print(time.time() - start_time)
        query = input("Enter your query('Q' to exit): ")
    print("Goodbye!")