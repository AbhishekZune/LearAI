from nltk.tokenize import sent_tokenize

corpus = '''
    In NLTK, a corpus (plural: corpora) is a collection of texts used for linguistic analysis. 
    NLTK includes several corpora for different languages, genres, and tasks like tokenization, POS tagging, sentiment analysis, etc.
    Welcome to this example of NLTK.
'''

result = sent_tokenize(corpus)

print(result)
