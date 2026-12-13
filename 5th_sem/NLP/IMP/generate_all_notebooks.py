# -*- coding: utf-8 -*-
"""
generate_all_notebooks.py
Generates clean, executable .ipynb Jupyter notebooks for Practicals 01 to 13.
"""

import os
import nbformat as nbf

OUTPUT_DIR = r"c:\Soham\Repositories\BT24DS_TY\5th_sem\NLP\IMP"

def make_notebook(title, sections, output_filename):
    nb = nbf.v4.new_notebook()
    cells = []
    
    # Title Markdown Cell
    cells.append(nbf.v4.new_markdown_cell(f"# {title}"))
    
    for section_title, explanation, code_str in sections:
        # Markdown explanation cell
        md_content = f"## {section_title}\n\n{explanation}"
        cells.append(nbf.v4.new_markdown_cell(md_content))
        
        # Code cell
        cells.append(nbf.v4.new_code_cell(code_str.strip()))
        
    nb['cells'] = cells
    
    out_path = os.path.join(OUTPUT_DIR, output_filename)
    with open(out_path, 'w', encoding='utf-8') as f:
        nbf.write(nb, f)
    print(f"Generated: {output_filename}")


# ==============================================================================
# 01_text_preprocessing_and_morphology.ipynb
# ==============================================================================
p01_sections = [
    (
        "1. Setup & Tokenization (Sentence and Word Tokenization)",
        "Download essential NLTK linguistic corpora and initialize spaCy's small English pipeline. "
        "Contrast naive whitespace splitting (`text.split()`) with linguistic word tokenization (`word_tokenize`) "
        "and unsupervised sentence boundary segmentation (`sent_tokenize`).",
        """import nltk, spacy
from nltk.corpus import stopwords, wordnet as wn
from nltk.tokenize import word_tokenize, sent_tokenize
from nltk.stem import PorterStemmer, WordNetLemmatizer

for pkg in ["punkt", "punkt_tab", "stopwords", "wordnet", "averaged_perceptron_tagger_eng"]:
    nltk.download(pkg, quiet=True)

nlp = spacy.load("en_core_web_sm")
text = "Don't blink! The data scientists are buying new computers for their user studies."

print("Split:", text.split())
print("Words:", word_tokenize(text))
print("Sentences:", sent_tokenize(text))"""
    ),
    (
        "2. Stemming vs. Lemmatization (With & Without POS Context)",
        "Demonstrate the difference between rule-based heuristic suffix chopping (`PorterStemmer`) and "
        "lexical dictionary lookup (`WordNetLemmatizer`). Observe that without part-of-speech context, the lemmatizer defaults to noun lookup.",
        """stemmer = PorterStemmer()
lemmatizer = WordNetLemmatizer()
pos_map = {"J": wn.ADJ, "V": wn.VERB, "R": wn.ADV}

for word, tag in nltk.pos_tag(word_tokenize(text)):
    if word.isalnum():
        wn_pos = pos_map.get(tag[0], wn.NOUN)
        print(f"{word:12} | Stem: {stemmer.stem(word):10} | Lemma(no POS): {lemmatizer.lemmatize(word.lower()):10} | Lemma(POS): {lemmatizer.lemmatize(word.lower(), pos=wn_pos)}")"""
    ),
    (
        "3. Stop-Word Removal & Analyzing Negation Loss",
        "Filter out stop words from the token stream. Note that standard stop-word lists include crucial negation particles like `'not'`, "
        "which can invert the semantic polarity of phrases (e.g. *Don't blink!*).",
        """stop_words = set(stopwords.words("english"))
tokens = word_tokenize(text)
filtered = [t for t in tokens if t.lower() not in stop_words and t.isalnum()]

print("Filtered:", filtered)
print("'not' in stopwords?", "not" in stop_words)"""
    ),
    (
        "4. spaCy Processing Pipeline & Morphological Feature Extraction",
        "Pass the raw sentence through spaCy's integrated statistical NLP pipeline to extract token lemmas, coarse Universal POS tags, "
        "stop-word indicators, and fine-grained morphological features (`tok.morph`).",
        """doc = nlp(text)
for tok in doc:
    print(f"{tok.text:12} | Lemma: {tok.lemma_:10} | POS: {tok.pos_:6} | Stop: {str(tok.is_stop):5} | Morph: {tok.morph}")"""
    ),
    (
        "5. Inflectional vs. Derivational Morphology & NLTK vs. spaCy Comparison",
        "Examine how stemmers and lemmatizers treat inflectional variations (e.g., tense/plurality) versus derivational affixes (forming new lexical categories). "
        "Compare NLTK and spaCy tokenization on hyphenated compound modifiers.",
        """# Inflection vs Derivation
words = ["studies", "studying", "studied", "happiness", "unhappy", "computer", "computation"]
for w in words:
    print(f"{w:12} -> Porter: {stemmer.stem(w):10} | spaCy: {nlp(w)[0].lemma_}")

# Tokenizer comparison
test = "The U.S. isn't a state-of-the-art lab."
print("\\nNLTK :", word_tokenize(test))
print("spaCy:", [t.text for t in nlp(test)])"""
    ),
    (
        "6. Word Cloud Visualization using Lemmatized Tokens",
        "Extract lemmatized, non-stop content words from a paragraph and render a frequency-weighted Word Cloud visualization using Matplotlib.",
        """import matplotlib.pyplot as plt
from wordcloud import WordCloud

para = ("Data scientists study data. The scientists collect data, clean data and build models. "
        "Models learn from data, and good models help scientists make decisions. "
        "Studying user behaviour helps scientists improve the models.")

lemmas = [t.lemma_.lower() for t in nlp(para) if t.is_alpha and not t.is_stop]
wc = WordCloud(width=800, height=400, background_color="white").generate(" ".join(lemmas))

plt.figure(figsize=(10, 5))
plt.imshow(wc, interpolation="bilinear")
plt.axis("off")
plt.title("Word Cloud of Lemmatized Cleaned Tokens", fontsize=14)
plt.show()"""
    )
]

make_notebook(
    "Practical 01: Text Preprocessing and Morphological Analysis",
    p01_sections,
    "01_text_preprocessing_and_morphology.ipynb"
)


# ==============================================================================
# 02_finding_the_structure_of_documents_and_extracting_document_features.ipynb
# ==============================================================================
p02_sections = [
    (
        "1. Setup & Corpus Preparation",
        "Prepare the environment by loading NLTK tokenizers and part-of-speech taggers, defining a multi-paragraph sample text with abbreviations and entity references.",
        """import nltk
from nltk.tokenize import sent_tokenize, word_tokenize

for pkg in ["punkt_tab", "averaged_perceptron_tagger_eng"]:
    nltk.download(pkg, quiet=True)

text = \"\"\"
Natural Language Processing (NLP) is a subfield of artificial intelligence. It focuses on the interaction between computers and humans.

Dr. Smith from Acme Corp announced a new breakthrough on October 22, 2026. The research facility is located in San Francisco, California.
\"\"\""""
    ),
    (
        "2. Paragraph Segmentation (Structural Splitting)",
        "Segment the unstructured document into macro-level paragraphs by splitting along double newline delimiters (`\\n\\n`).",
        """paragraphs = [p.strip() for p in text.strip().split("\\n\\n")]
print(f"Total Paragraphs: {len(paragraphs)}")"""
    ),
    (
        "3. Sentence Segmentation, Word Tokenization & POS Feature Extraction",
        "Traverse each paragraph hierarchically, breaking text into constituent sentences with `sent_tokenize` (which handles abbreviations like *Dr.* correctly), "
        "then tokenizing into words and extracting Penn Treebank POS tags.",
        """for i, para in enumerate(paragraphs, 1):
    # Sentence Segmentation
    sentences = sent_tokenize(para)
    print(f"\\nParagraph {i} ({len(sentences)} sentences):")
    
    for j, sent in enumerate(sentences, 1):
        # Word Tokenization & POS Tagging
        words = word_tokenize(sent)
        pos_tags = nltk.pos_tag(words)
        
        print(f"  Sentence {j}: {sent}")
        print(f"  POS Tags (First 5): {pos_tags[:5]}")"""
    )
]

make_notebook(
    "Practical 02: Finding Document Structure & Extracting Document Features",
    p02_sections,
    "02_finding_the_structure_of_documents_and_extracting_document_features.ipynb"
)


# ==============================================================================
# 03a_bag_of_words.ipynb
# ==============================================================================
p03a_sections = [
    (
        "1. Setup & Corpus Definition",
        "Import required dependencies and define a controlled 4-document toy corpus with overlapping syntactic structures.",
        """import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import CountVectorizer

nltk.download("punkt_tab", quiet=True)
nltk.download("stopwords", quiet=True)

docs = [
    "The girl bought a chocolate",
    "The boy ate the chocolate",
    "The girl bought a toy",
    "The girl played with the toy",
]"""
    ),
    (
        "2. Text Preprocessing & Vocabulary Construction",
        "Normalize documents by lowercasing, stripping punctuation, and removing English stop words. Build a sorted, deduplicated vocabulary vector.",
        """stop_words = set(stopwords.words("english"))
processed = [[t for t in word_tokenize(d.lower()) if t.isalpha() and t not in stop_words] for d in docs]
vocab = sorted({w for doc in processed for w in doc})
print("Vocabulary:", vocab)"""
    ),
    (
        "3. Manual Bag of Words (Term-Frequency) Matrix Computation",
        "Compute the term-frequency vector for each document manually by counting term occurrences across the vocabulary.",
        """manual_bow = [[doc.count(w) for w in vocab] for doc in processed]
print("Manual BoW Matrix:")
for row in manual_bow:
    print(row)"""
    ),
    (
        "4. Verification with Scikit-learn CountVectorizer",
        "Vectorize the documents using scikit-learn's `CountVectorizer(stop_words='english')` and confirm numerical parity with the manual implementation.",
        """cv = CountVectorizer(stop_words="english")
sk_bow = cv.fit_transform(docs).toarray().tolist()

print("Sklearn BoW:")
for row in sk_bow:
    print(row)
print("Matches manual?", manual_bow == sk_bow)"""
    ),
    (
        "5. Limitation of BoW: Invariance to Word Order & Semantic Inversion",
        "Highlight the primary structural limitation of Bag-of-Words representations: since syntactic order is ignored, semantically inverted sentences produce identical vectors.",
        """s1, s2 = "The girl bought the toy", "The toy bought the girl"
vecs = CountVectorizer().fit_transform([s1, s2]).toarray()
print("Vector 1:", vecs[0])
print("Vector 2:", vecs[1])
print("\\nSame vector for opposite meanings?", (vecs[0] == vecs[1]).all())"""
    )
]

make_notebook(
    "Practical 03A: Document Representation using Bag of Words (BoW)",
    p03a_sections,
    "03a_bag_of_words.ipynb"
)


# ==============================================================================
# 03b_tf_idf.ipynb
# ==============================================================================
p03b_sections = [
    (
        "1. Manual TF-IDF Matrix Calculation",
        "Implement normalized Term Frequency (`TF = count / doc_length`) and standard un-smoothed Inverse Document Frequency (`IDF = ln(N / df)`) manually using NumPy.",
        """import numpy as np

corpus = [
    "Data science uses python",
    "Python is a language",
    "Data science is powerful science",
]

tokenized = [doc.lower().split() for doc in corpus]
vocab = sorted({w for doc in tokenized for w in doc})

# Word counts per document
counts = np.array([[doc.count(w) for w in vocab] for doc in tokenized], dtype=float)

# TF = count / doc_length, IDF = ln(N / df)
tf = counts / counts.sum(axis=1, keepdims=True)
idf = np.log(len(corpus) / (counts > 0).sum(axis=0))
tfidf = tf * idf

print("Vocabulary:", vocab)
print("\\nManual TF-IDF:\\n", np.round(tfidf, 3))"""
    ),
    (
        "2. The Zero-IDF Edge Case (Word Present in All Documents)",
        "Demonstrate the zero-IDF phenomenon: if a word appears in every document in the corpus ($df = N$), un-smoothed IDF evaluates to $\\ln(1) = 0.0$, eliminating the term from consideration.",
        """corpus_all = [d + " learning" for d in corpus]
tok_all = [d.lower().split() for d in corpus_all]
idf_learning = np.log(len(tok_all) / sum("learning" in d for d in tok_all))
print("IDF of 'learning' (present in all docs):", idf_learning)"""
    ),
    (
        "3. Impact of Stop-Word Removal on TF-IDF Weights",
        "Observe how removing stop words reallocates probability mass and increases TF-IDF weights for informative topical content words.",
        """from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS

clean_tok = [[w for w in doc if w not in ENGLISH_STOP_WORDS] for doc in tokenized]
clean_vocab = sorted({w for doc in clean_tok for w in doc})
counts_c = np.array([[doc.count(w) for w in clean_vocab] for doc in clean_tok], dtype=float)
tfidf_c = (counts_c / counts_c.sum(axis=1, keepdims=True)) * np.log(len(clean_tok) / (counts_c > 0).sum(axis=0))

print("Clean Vocab:", clean_vocab)
print("\\nClean TF-IDF:\\n", np.round(tfidf_c, 3))"""
    ),
    (
        "4. Comparison with Scikit-learn TfidfVectorizer (Default vs. Raw)",
        "Compare default scikit-learn settings (which apply Laplace-smoothed IDF and L2 unit-norm normalization) with raw, un-normalized TF-IDF computation.",
        """from sklearn.feature_extraction.text import TfidfVectorizer

# Default (uses smoothed IDF and L2 normalization)
vec_default = TfidfVectorizer(token_pattern=r"(?u)\\b\\w+\\b")
print("Sklearn Default:\\n", np.round(vec_default.fit_transform(corpus).toarray(), 3))

# Unnormalized & Unsmoothed (raw count for TF, +1 added to IDF)
vec_raw = TfidfVectorizer(token_pattern=r"(?u)\\b\\w+\\b", norm=None, smooth_idf=False)
print("\\nSklearn Raw:\\n", np.round(vec_raw.fit_transform(corpus).toarray(), 3))"""
    ),
    (
        "5. Information Retrieval & Document Ranking via Cosine Similarity",
        "Transform an incoming search query into TF-IDF vector space and rank corpus documents using Cosine Similarity.",
        """from sklearn.metrics.pairwise import cosine_similarity

vec = TfidfVectorizer(stop_words="english")
doc_vecs = vec.fit_transform(corpus)
query_vec = vec.transform(["python language"])

scores = cosine_similarity(query_vec, doc_vecs).ravel()
for i in np.argsort(-scores):
    print(f"{scores[i]:.3f} -> {corpus[i]}")"""
    )
]

make_notebook(
    "Practical 03B: Document Representation using TF-IDF and Document Ranking",
    p03b_sections,
    "03b_tf_idf.ipynb"
)


# ==============================================================================
# 04_pos_and_ner.ipynb
# ==============================================================================
p04_sections = [
    (
        "1. Single-Sentence POS Tagging & Named Entity Recognition (NLTK vs. spaCy)",
        "Contrast NLTK's Penn Treebank Averaged Perceptron tagger and Maximum Entropy chunker against spaCy's Universal Dependencies and transition-based NER.",
        """import nltk, spacy
from spacy.tokens import Doc
from nltk.corpus import brown
from sklearn.metrics import accuracy_score, f1_score, classification_report

for pkg in ["punkt_tab", "averaged_perceptron_tagger_eng", "maxent_ne_chunker_tab", "words", "brown", "universal_tagset"]:
    nltk.download(pkg, quiet=True)

nlp = spacy.load("en_core_web_sm")

sentence = "Alice works at Google in London."
tokens = nltk.word_tokenize(sentence)

print("NLTK POS :", nltk.pos_tag(tokens))
print("spaCy POS:", [(t.text, t.pos_) for t in nlp(sentence)])

tree = nltk.ne_chunk(nltk.pos_tag(tokens))
print("NLTK NER :", [(" ".join(w for w, _ in c), c.label()) for c in tree if hasattr(c, "label")])
print("spaCy NER:", [(e.text, e.label_) for e in nlp(sentence).ents])"""
    ),
    (
        "2. Quantitative POS Tagging Evaluation on Brown Corpus (News Category)",
        "Benchmark NLTK and spaCy POS tagging accuracy against 300 gold-annotated sentences from the Brown News corpus using the Universal tagset.",
        """gold_sents = brown.tagged_sents(categories="news", tagset="universal")[:300]
spacy_map = {"PROPN": "NOUN", "AUX": "VERB", "CCONJ": "CONJ", "SCONJ": "CONJ", "PART": "PRT", "PUNCT": ".", "INTJ": "X"}

y_true, y_nltk, y_spacy = [], [], []
for sent in gold_sents:
    words = [w for w, _ in sent]
    y_true += [t for _, t in sent]
    y_nltk += [t for _, t in nltk.pos_tag(words, tagset="universal")]
    y_spacy += [spacy_map.get(t.pos_, t.pos_) for t in nlp(Doc(nlp.vocab, words=words))]

print(f"NLTK POS Accuracy : {accuracy_score(y_true, y_nltk):.3f}")
print(f"spaCy POS Accuracy: {accuracy_score(y_true, y_spacy):.3f}")"""
    ),
    (
        "3. Quantitative NER Evaluation (Token-Level vs. Entity-Level F1-Score)",
        "Evaluate token-level IOB2 tagging accuracy and weighted F1 scores for NLTK and spaCy over a gold-standard dataset.",
        """gold_data = [
    ("Alice works at Google in London .".split(), ["B-PERSON", "O", "O", "B-ORGANIZATION", "O", "B-GPE", "O"]),
    ("Steve Jobs founded Apple in California .".split(), ["B-PERSON", "I-PERSON", "O", "B-ORGANIZATION", "O", "B-GPE", "O"]),
    ("Barack Obama visited Mumbai last year .".split(), ["B-PERSON", "I-PERSON", "O", "B-GPE", "O", "O", "O"]),
    ("Microsoft opened a new office in Pune .".split(), ["B-ORGANIZATION", "O", "O", "O", "O", "O", "B-GPE", "O"]),
    ("Tata Motors is based in Mumbai .".split(), ["B-ORGANIZATION", "I-ORGANIZATION", "O", "O", "O", "B-GPE", "O"]),
]
KEEP = {"PERSON", "ORGANIZATION", "GPE"}

def get_nltk_iob(tokens):
    tags = []
    for node in nltk.ne_chunk(nltk.pos_tag(tokens)):
        if isinstance(node, nltk.Tree) and node.label() in KEEP:
            tags += [("B-" if i == 0 else "I-") + node.label() for i in range(len(node))]
        elif isinstance(node, nltk.Tree):
            tags += ["O"] * len(node)
        else:
            tags.append("O")
    return tags

def get_spacy_iob(tokens):
    tags = []
    for t in nlp(Doc(nlp.vocab, words=tokens)):
        lab = "ORGANIZATION" if t.ent_type_ == "ORG" else t.ent_type_
        tags.append(f"{t.ent_iob_}-{lab}" if t.ent_iob_ != "O" and lab in KEEP else "O")
    return tags

flat = lambda nested: [x for sub in nested for x in sub]
true_tags  = [tags for _, tags in gold_data]
nltk_tags  = [get_nltk_iob(toks) for toks, _ in gold_data]
spacy_tags = [get_spacy_iob(toks) for toks, _ in gold_data]

print(f"NLTK  -> Token Acc: {accuracy_score(flat(true_tags), flat(nltk_tags)):.3f} | Token F1: {f1_score(flat(true_tags), flat(nltk_tags), average='weighted'):.3f}")
print(f"spaCy -> Token Acc: {accuracy_score(flat(true_tags), flat(spacy_tags)):.3f} | Token F1: {f1_score(flat(true_tags), flat(spacy_tags), average='weighted'):.3f}")
print("\\nspaCy Report:\\n", classification_report(flat(true_tags), flat(spacy_tags), zero_division=0))"""
    )
]

make_notebook(
    "Practical 04: Part-of-Speech Tagging and Named Entity Recognition (NER)",
    p04_sections,
    "04_pos_and_ner.ipynb"
)


# ==============================================================================
# 05_regex_and_cfg.ipynb
# ==============================================================================
p05_sections = [
    (
        "1. Vocabulary, Regular Expression Pattern & CFG Definition",
        "Define a domain lexicon and construct both a rigid linear regex pattern and a generative Context-Free Grammar (CFG) for syntactic constituency parsing.",
        """import re
from nltk import CFG
from nltk.parse import ChartParser

DET  = ["the", "a", "an"]
NOUN = ["cat", "dog", "student", "teacher", "boy", "girl", "book", "food", "cricket"]
VERB = ["eats", "likes", "reads", "writes", "plays", "teaches", "buys"]
KNOWN = set(DET + NOUN + VERB)

# 1. Regex Pattern: Det + Noun + Verb + Noun
alt = lambda words: "(?:" + "|".join(words) + ")"
regex_pat = rf"{alt(DET)}\\s+{alt(NOUN)}\\s+{alt(VERB)}\\s+{alt(NOUN)}"

# 2. CFG Grammar
quote = lambda words: " | ".join(repr(w) for w in words)
grammar = CFG.fromstring(f\"\"\"
S   -> NP VP
NP  -> Det N | N
VP  -> V NP
Det -> {quote(DET)}
N   -> {quote(NOUN)}
V   -> {quote(VERB)}
\"\"\")
parser = ChartParser(grammar)"""
    ),
    (
        "2. Sentence Validation Functions & Single Sentence Parse Tree",
        "Implement sentence cleaners and parsers. Validate *'The cat eats food.'* across both regex and CFG systems, rendering the hierarchical parse tree.",
        """def clean(sent):
    return re.sub(r"[.!?]$", "", sent.strip().lower())

def is_valid_regex(sent):
    return bool(re.fullmatch(regex_pat, clean(sent)))

def parse_cfg(sent):
    words = clean(sent).split()
    if any(w not in KNOWN for w in words):
        return []
    return list(parser.parse(words))

sentence = "The cat eats food."
trees = parse_cfg(sentence)
print("Regex Valid:", is_valid_regex(sentence))
print("CFG Valid  :", bool(trees))
if trees:
    trees[0].pretty_print()"""
    ),
    (
        "3. Comparative Evaluation: Regular Expressions vs. CFG",
        "Compare syntactic coverage across sentences with variable noun phrase structures. Note that neither system enforces semantic plausibility (*'The food eats cat'* passes both).",
        """tests = [
    "The cat eats food",       # Both valid
    "The cat eats the food",   # Regex fails (no object Det slot), CFG passes
    "Cat eats food",           # Regex fails (requires Det), CFG passes
    "The cat eats",            # Both fail (missing object)
    "The food eats cat",       # Both pass (syntactically valid, semantically absurd)
]

for s in tests:
    print(f"{s:24} | Regex: {str(is_valid_regex(s)):5} | CFG: {bool(parse_cfg(s))}")"""
    ),
    (
        "4. Recursive CFG for Arbitrary Prepositional Phrase (PP) Chaining",
        "Extend the grammar with recursive rules (`NP -> NP PP`) to support prepositional modifier chaining, demonstrating structural PP attachment ambiguity.",
        """rec_grammar = CFG.fromstring(f\"\"\"
S   -> NP VP
NP  -> Det N | N | NP PP
PP  -> P NP
VP  -> V NP
Det -> {quote(DET)}
N   -> {quote(NOUN + ['mat', 'door'])}
V   -> {quote(VERB)}
P   -> 'on' | 'near'
\"\"\")
rec_parser = ChartParser(rec_grammar)

for s in ["the cat eats food", "the cat on the mat near the door eats food"]:
    trees = list(rec_parser.parse(s.split()))
    print(f"\\n'{s}' -> {len(trees)} parse tree(s)")
    trees[0].pretty_print()"""
    )
]

make_notebook(
    "Practical 05: Regular Expressions, Context-Free Grammars & Constituency Parsing",
    p05_sections,
    "05_regex_and_cfg.ipynb"
)


# ==============================================================================
# 06_dependency_parsing_and_treebanks.ipynb
# ==============================================================================
p06_sections = [
    (
        "1. Setup & spaCy English Model Initialization",
        "Initialize spaCy's English pipeline and process a sample sentence to establish dependency graphs.",
        """import spacy, pandas as pd

nlp = spacy.load("en_core_web_sm")
text = "The cat sat on the mat."
doc = nlp(text)"""
    ),
    (
        "2. Dependency Feature Extraction & DataFrame Representation",
        "Extract token-level dependency relations (`token.dep_`), parent heads (`token.head.text`), and POS tags into a structured DataFrame.",
        """parse_data = []
for token in doc:
    parse_data.append({
        "Word": token.text,
        "POS": token.pos_,
        "Dependency": token.dep_,
        "Head": token.head.text
    })

df = pd.DataFrame(parse_data)
display(df)"""
    ),
    (
        "3. Dependency Tree Visualization using displaCy",
        "Render the directed dependency arcs and grammatical relation labels visually using spaCy's `displacy` tool.",
        """from spacy import displacy

displacy.render(doc, style="dep", options={"compact": True, "distance": 90}, jupyter=True)"""
    ),
    (
        "4. NLTK Constituency Parsing with Context-Free Grammar (CFG)",
        "Contrasting phrase-structure parsing with dependency parsing by building and pretty-printing a constituent syntax tree.",
        """from nltk import CFG
from nltk.parse import ChartParser

grammar = CFG.fromstring(\"\"\"
  S -> NP VP
  NP -> Det N
  VP -> V PP
  PP -> P NP
  Det -> 'The' | 'the'
  N -> 'cat' | 'mat'
  V -> 'sat'
  P -> 'on'
\"\"\")

parser = ChartParser(grammar)
sentence = "The cat sat on the mat".split()

for tree in parser.parse(sentence):
    print(tree)
    tree.pretty_print()"""
    ),
    (
        "5. Syntactic Tree Analysis using the Penn Treebank Corpus",
        "Load and inspect real-world human-annotated syntactic trees from the Wall Street Journal section of the Penn Treebank.",
        """import nltk
from nltk.corpus import treebank

nltk.download('treebank', quiet=True)
sentences = treebank.parsed_sents()
print(f"Total parsed sentences in treebank sample: {len(sentences)}")

first_tree = sentences[0]
print("\\nExample Parsed Tree:")
print(first_tree)
first_tree.pretty_print()"""
    )
]

make_notebook(
    "Practical 06: Dependency Parsing and Syntactic Treebanks",
    p06_sections,
    "06_dependency_parsing_and_treebanks.ipynb"
)


# ==============================================================================
# 07_implementation_of_top_down,_bottom_up_and_chart_cyk_parsing_algorithms.ipynb
# ==============================================================================
p07_sections = [
    (
        "1. Top-Down Parsing Algorithm (Recursive Descent)",
        "Implement a top-down recursive descent parser that expands grammar rules starting from root symbol `S` to match terminal tokens.",
        """sentence = "the cat chased mouse".split()
grammar = {
    "S": [["NP", "VP"]],
    "NP": [["Det", "N"]],
    "VP": [["V", "NP"], ["V"]],
    "Det": [["the"]],
    "N": [["cat"], ["mouse"]],
    "V": [["chased"]],
}

def top_down(tokens, sym="S", idx=0):
    if sym not in grammar:  # Terminal word
        return idx + 1 if idx < len(tokens) and tokens[idx] == sym else -1
    for rule in grammar[sym]:
        curr = idx
        for part in rule:
            curr = top_down(tokens, part, curr)
            if curr == -1:
                break
        if curr != -1:
            return curr
    return -1

print("Top-Down Result:", top_down(sentence) == len(sentence))"""
    ),
    (
        "2. Bottom-Up Parsing Algorithm (Shift-Reduce)",
        "Implement a stack-based Shift-Reduce parser. Observe that greedy bottom-up parsing without lookahead or backtracking is vulnerable to shift-reduce conflicts.",
        """rules = {
    ("the",): "Det",
    ("cat",): "N",
    ("mouse",): "N",
    ("chased",): "V",
    ("Det", "N"): "NP",
    ("V", "NP"): "VP",
    ("NP", "VP"): "S",
}

def bottom_up(tokens):
    stack, rem = [], list(tokens)
    while True:
        # Reduce if any suffix on stack matches a rule
        for i in range(1, len(stack) + 1):
            if tuple(stack[-i:]) in rules:
                stack = stack[:-i] + [rules[tuple(stack[-i:])]]
                break
        else:
            # Otherwise Shift next token, or stop if empty
            if not rem:
                break
            stack.append(rem.pop(0))
    return stack == ["S"]

print("Bottom-Up Result:", bottom_up(sentence))"""
    ),
    (
        "3. Chart Parsing Algorithm (Cocke-Younger-Kasami / CYK in CNF)",
        "Implement the CYK dynamic programming chart parsing algorithm for grammars in Chomsky Normal Form (CNF), evaluating substring spans in $O(n^3)$ time.",
        """cnf = {
    "S": [("NP", "VP")],
    "NP": [("Det", "N")],
    "VP": [("V", "NP")],
    "Det": [("the",)],
    "N": [("cat",), ("mouse",)],
    "V": [("chased",)],
}

def cyk(tokens):
    n = len(tokens)
    table = [[set() for _ in range(n + 1)] for _ in range(n + 1)]
    # Base case: match single words
    for i, w in enumerate(tokens):
        for lhs, rhs_list in cnf.items():
            if (w,) in rhs_list:
                table[1][i + 1].add(lhs)
    # Dynamic programming: combine spans of length l
    for l in range(2, n + 1):
        for i in range(1, n - l + 2):
            for k in range(1, l):
                for lhs, rhs_list in cnf.items():
                    for rhs in rhs_list:
                        if len(rhs) == 2 and rhs[0] in table[k][i] and rhs[1] in table[l - k][i + k]:
                            table[l][i].add(lhs)
    return "S" in table[n][1]

print("CYK Chart Result (for 'the cat chased mouse'):", cyk(sentence))"""
    )
]

make_notebook(
    "Practical 07: Implementation of Top-Down, Bottom-Up & Chart (CYK) Parsing Algorithms",
    p07_sections,
    "07_implementation_of_top_down,_bottom_up_and_chart_cyk_parsing_algorithms.ipynb"
)


# ==============================================================================
# 08_wsd_and_ambiguity.ipynb
# ==============================================================================
p08_sections = [
    (
        "1. Lexical Ambiguity: Exploring Polysemous Word Senses in WordNet",
        "Query WordNet synsets for the polysemous noun *'bank'* to inspect definitions of competing senses.",
        """import nltk
from nltk import word_tokenize, CFG
from nltk.corpus import wordnet as wn, stopwords
from nltk.stem import WordNetLemmatizer
from nltk.wsd import lesk
from nltk.parse import ChartParser

for pkg in ["wordnet", "omw-1.4", "punkt_tab", "stopwords"]:
    nltk.download(pkg, quiet=True)

# Inspect senses of 'bank'
for i, s in enumerate(wn.synsets("bank", pos=wn.NOUN)[:5], 1):
    print(f"{i}. {s.name():42} -> {s.definition()[:60]}")"""
    ),
    (
        "2. Benchmark Dataset & WSD Methods Implementation",
        "Define evaluation sentences and implement four Word Sense Disambiguation methods: Keyword Rules, First-Sense Baseline, standard NLTK Lesk, and an extended Gloss Overlap algorithm.",
        """test = [
    ("I deposited money in the bank.", "FIN"),
    ("She opened a bank account.", "FIN"),
    ("The bank approved my loan application.", "FIN"),
    ("He sat on the bank of the river.", "RIV"),
    ("The children played near the river bank.", "RIV"),
    ("Fishing from the bank of the lake is relaxing.", "RIV"),
    ("I went to the bank.", "?"),  # Truly ambiguous -> should abstain
]

FIN_SYN, RIV_SYN = wn.synset("depository_financial_institution.n.01"), wn.synset("bank.n.01")
to_label = lambda syn: "FIN" if syn == FIN_SYN else ("RIV" if syn == RIV_SYN else ("?" if syn is None else "OTHER"))

# Method A: Keyword Rules
def rule_wsd(s):
    s = s.lower()
    if any(w in s for w in ["money", "deposit", "account", "loan"]): return "FIN"
    if any(w in s for w in ["river", "water", "shore", "fishing"]): return "RIV"
    return "?"

# Method B: First-Sense Baseline
first_sense = lambda s: to_label(wn.synsets("bank", pos=wn.NOUN)[0])

# Method C: Standard NLTK Lesk
nltk_lesk = lambda s: to_label(lesk(word_tokenize(s), "bank", pos="n"))

# Method D: Improved Gloss Overlap (Stopwords removed + Lemmatized + Related Synsets)
STOP, lemm = set(stopwords.words("english")), WordNetLemmatizer()
bag = lambda txt: {lemm.lemmatize(w.lower()) for w in word_tokenize(txt) if w.isalpha() and w.lower() not in STOP}

def get_signature(syn):
    related = [syn] + syn.hypernyms() + syn.hyponyms()
    return bag(" ".join(r.definition() + " " + " ".join(r.examples()) for r in related))

SIGS = {"FIN": get_signature(FIN_SYN), "RIV": get_signature(RIV_SYN)}

def overlap_wsd(s):
    ctx = bag(s) - {"bank"}
    scores = {k: len(ctx & sig) for k, sig in SIGS.items()}
    if scores["FIN"] == scores["RIV"]: return "?"  # Tie or zero overlap
    return max(scores, key=scores.get)"""
    ),
    (
        "3. Quantitative Evaluation & Comparative Performance Analysis",
        "Benchmark the four WSD methods against ground-truth labels and verify that ambiguous inputs correctly abstain.",
        """methods = {"Rules": rule_wsd, "First-Sense": first_sense, "NLTK Lesk": nltk_lesk, "Overlap": overlap_wsd}
labelled = [(s, g) for s, g in test if g != "?"]

for name, fn in methods.items():
    correct = sum(fn(s) == g for s, g in labelled)
    print(f"{name:12} -> {correct}/{len(labelled)} correct")

print("\\nAmbiguous check ('I went to the bank.'):", overlap_wsd("I went to the bank."))"""
    ),
    (
        "4. Structural Ambiguity: Resolving Prepositional Phrase (PP) Attachment via CFG",
        "Parse the classic structurally ambiguous sentence *'I saw the man with the telescope'* into its 2 constituent parse trees (instrument VP-attachment vs modifier NP-attachment).",
        """grammar = CFG.fromstring(\"\"\"
S   -> NP VP
NP  -> Det N | NP PP | 'I'
VP  -> V NP | VP PP
PP  -> P NP
Det -> 'the'
N   -> 'man' | 'telescope'
V   -> 'saw'
P   -> 'with'
\"\"\")

trees = list(ChartParser(grammar).parse("I saw the man with the telescope".split()))
print(f"\\nFound {len(trees)} parse trees:")
for t in trees:
    t.pretty_print()"""
    )
]

make_notebook(
    "Practical 08: Word Sense Disambiguation (WSD) & Structural Ambiguity",
    p08_sections,
    "08_wsd_and_ambiguity.ipynb"
)


# ==============================================================================
# 09_ngramusingbrown.ipynb
# ==============================================================================
p09_sections = [
    (
        "1, 2 & 3. Setup, Vocabulary & Bigram/Trigram Extraction",
        "Preprocess the 1.16-million word Brown corpus and extract bigram and trigram frequency counts.",
        """import nltk
from collections import Counter
from nltk.corpus import brown
from nltk.tokenize import word_tokenize
from nltk.util import ngrams

for pkg in ["brown", "punkt_tab"]:
    nltk.download(pkg, quiet=True)

words = [w.lower() for w in brown.words()]
vocab = set(words)

bigrams = Counter(ngrams(words, 2))
trigrams = Counter(ngrams(words, 3))

print("Total words:", len(words), "| Unique vocab:", len(vocab))
print("Count of ('the', 'king'):", bigrams[("the", "king")])"""
    ),
    (
        "4 & 5. Trigram MLE Prediction & Next-Word Suggestions",
        "Implement a Trigram Maximum Likelihood Estimation (MLE) prediction function to suggest the top 3 most likely next words given conditioning contexts.",
        """def suggest_next_word(text):
    w1, w2 = word_tokenize(text.lower())[-2:]
    denom = bigrams[(w1, w2)]
    if denom == 0:
        return []
    
    probs = {w: trigrams[(w1, w2, w)] / denom for w in vocab if trigrams[(w1, w2, w)] > 0}
    return sorted(probs.items(), key=lambda x: x[1], reverse=True)[:3]

for prompt in ["I am the king", "I am the king of", "I am the king of france"]:
    print(f"'{prompt}' -> {suggest_next_word(prompt)}")"""
    )
]

make_notebook(
    "Practical 09: N-Gram Language Modelling using the Brown Corpus",
    p09_sections,
    "09_ngramusingbrown.ipynb"
)


# ==============================================================================
# 10_comparative_n_gram_language_modelling_for_english_and_hindi.ipynb
# ==============================================================================
p10_sections = [
    (
        "1, 2 & 3. Setup, Parallel Corpora & Script-Aware Tokenization",
        "Define parallel English and Hindi domain corpora and apply script-aware tokenizers (`indic_tokenize` for Devanagari script).",
        """from collections import Counter
import nltk
from nltk.tokenize import word_tokenize
from nltk.util import ngrams
from indicnlp.tokenize import indic_tokenize

nltk.download("punkt_tab", quiet=True)

en_text = \"\"\"
education helps students learn.
education helps students grow.
students learn natural language processing.
students learn language modelling.
natural language processing helps students learn.
\"\"\"

hi_text = \"\"\"
विद्यार्थी भाषा सीखते हैं ।
विद्यार्थी हिंदी सीखते हैं ।
विद्यार्थी भाषा समझते हैं ।
हिंदी भाषा सीखना उपयोगी है ।
विद्यार्थी हिंदी भाषा सीखते हैं ।
\"\"\"

en_tokens = word_tokenize(en_text.lower())
hi_tokens = indic_tokenize.trivial_tokenize(hi_text, lang="hi")

print(f"English: {len(en_tokens)} tokens | {len(set(en_tokens))} vocab")
print(f"Hindi  : {len(hi_tokens)} tokens | {len(set(hi_tokens))} vocab")"""
    ),
    (
        "4, 5 & 6. Training, Frequency Distribution & Next-Word Prediction",
        "Train unigram and bigram transition probability models and evaluate cross-lingual next-word completions.",
        """def train_ngrams(tokens):
    uni = Counter(tokens)
    bi = Counter(ngrams(tokens, 2))
    
    uni_prob = {w: c / len(tokens) for w, c in uni.items()}
    bi_prob = {(w1, w2): c / uni[w1] for (w1, w2), c in bi.items()}
    return uni, bi, uni_prob, bi_prob

en_uni, en_bi, en_up, en_bp = train_ngrams(en_tokens)
hi_uni, hi_bi, hi_up, hi_bp = train_ngrams(hi_tokens)

for lang, uni, up, bi, bp in [("ENGLISH", en_uni, en_up, en_bi, en_bp), ("HINDI", hi_uni, hi_up, hi_bi, hi_bp)]:
    print(f"\\n--- {lang} TOP UNIGRAMS ---")
    for w, c in uni.most_common(3):
        print(f"{w:15} | Count: {c} | P: {up[w]:.3f}")
        
    print(f"--- {lang} TOP BIGRAMS ---")
    for (w1, w2), c in bi.most_common(3):
        print(f"{w1} -> {w2:15} | Count: {c} | P: {bp[(w1, w2)]:.3f}")

def predict_next(word, bi_prob):
    matches = [(w2, p) for (w1, w2), p in bi_prob.items() if w1 == word]
    return sorted(matches, key=lambda x: x[1], reverse=True)

print("\\nNext after 'students':", predict_next("students", en_bp))
print("Next after 'विद्यार्थी':", predict_next("विद्यार्थी", hi_bp))"""
    )
]

make_notebook(
    "Practical 10: Comparative N-Gram Language Modelling for English and Hindi",
    p10_sections,
    "10_comparative_n_gram_language_modelling_for_english_and_hindi.ipynb"
)


# ==============================================================================
# 11_predicate_argument_structure.ipynb
# ==============================================================================
p11_sections = [
    (
        "1. Setup & Rule-Based Predicate-Argument Frame Extractor",
        "Implement a rule-based Semantic Role Labeler that maps dependency parse subtrees to PropBank arguments (`ARG0`, `ARG1`, `ARG2`).",
        """import nltk, spacy
from nltk.corpus import propbank

nltk.download("propbank", quiet=True)
nlp = spacy.load("en_core_web_sm")

def get_phrase(tok, skip_self=False):
    return " ".join(t.text for t in tok.subtree if not (skip_self and t == tok))

def extract_frames(sentence):
    frames = []
    for tok in nlp(sentence):
        if tok.pos_ != "VERB":
            continue
        frame = {"Predicate": tok.lemma_}
        for ch in tok.children:
            if ch.dep_ == "nsubj":
                frame["ARG0 (Agent)"] = get_phrase(ch)
            elif ch.dep_ in ("dobj", "nsubjpass"):
                frame["ARG1 (Patient)"] = get_phrase(ch)
            elif ch.dep_ == "agent":
                frame["ARG0 (Agent)"] = get_phrase(ch, skip_self=True)
            elif ch.dep_ == "dative" or (ch.dep_ == "prep" and ch.text.lower() == "to"):
                frame["ARG2 (Recipient)"] = get_phrase(ch, skip_self=(ch.dep_ == "prep"))
            elif ch.dep_ == "prep" and ch.text.lower() == "with":
                frame["ARG2 (Instrument)"] = get_phrase(ch, skip_self=True)
            elif ch.dep_ == "prep":
                frame[f"Mod ({ch.text})"] = get_phrase(ch, skip_self=True)
        frames.append(frame)
    return frames"""
    ),
    (
        "2 & 3. Frame Extraction, Voice Invariance & PropBank Ground Truth",
        "Extract semantic frames across active, passive, and ditransitive sentences, verifying argument consistency against official PropBank rolesets (`cook.01`, `give.01`).",
        """sentences = [
    "Riya opened the door with a key.",
    "The door was opened by Riya.",
    "The teacher gave the students a test.",
    "Arjun sent a letter to Meera.",
]

for s in sentences:
    print(f"\\nSentence: {s}")
    for f in extract_frames(s):
        print(" ->", f)

print("\\n--- PropBank Ground Truth: 'cook.01' ---")
roleset = propbank.roleset("cook.01")
for role in roleset.findall("roles/role"):
    print(f"  ARG{role.attrib['n']}: {role.attrib['descr']}")"""
    ),
    (
        "4. Linguistic Edge Cases: Limitations of Purely Rule-Based Semantic Parsing",
        "Demonstrate failure modes in heuristic rule-based SRL on unaccusative verbs (*'The door opened'*) and passive ditransitives.",
        """hard_cases = [
    "Arjun was given a book by Riya.",             # Passive ditransitive
    "Riya bought a car from Arjun.",               # 'from Arjun' is ARG2 (seller)
    "Riya opened the door and closed the window.", # Shared subject missed on 2nd verb
    "The door opened.",                            # Patient wrongly tagged as ARG0 (agent)
]

print("\\n--- Edge Cases ---")
for s in hard_cases:
    print(s, "->", extract_frames(s))"""
    )
]

make_notebook(
    "Practical 11: Semantic Parsing and Predicate-Argument Structure",
    p11_sections,
    "11_predicate_argument_structure.ipynb"
)


# ==============================================================================
# 12_languagemodeladaptation.ipynb
# ==============================================================================
p12_sections = [
    (
        "1 & 2. Setup, Corpora Normalization & Unified Vocabulary Construction",
        "Load general-domain (Brown) and target financial-domain (Reuters) corpora, construct a unified vocabulary, and normalize sentence sequences.",
        """import nltk
from collections import Counter
from nltk.corpus import brown, reuters
from nltk.util import ngrams

for pkg in ["brown", "reuters"]:
    nltk.download(pkg, quiet=True)

clean = lambda sents: [[w.lower() for w in s if w.isalpha()] for s in sents if len(s) > 1]
gen_sents = clean(brown.sents())
dom_sents = clean(reuters.sents())

vocab = {w for s in gen_sents + dom_sents for w in s}
V = len(vocab)
print(f"Brown: {len(gen_sents)} sents | Reuters: {len(dom_sents)} sents | Vocab: {V}")"""
    ),
    (
        "3 & 4. N-Gram Training, Laplace Smoothing & Linear Interpolation",
        "Train bigram frequency models for both corpora and apply linear interpolation with Laplace smoothing to adapt probabilities toward the target domain.",
        """def train_bigram(sents):
    bi = Counter(g for s in sents for g in ngrams(s, 2))
    ctx = Counter(g for s in sents for g in ngrams(s, 1))
    return bi, ctx

gen_bi, gen_ctx = train_bigram(gen_sents)
dom_bi, dom_ctx = train_bigram(dom_sents)

prob_add1 = lambda bi, ctx, w1, w2: (bi[(w1, w2)] + 1) / (ctx[(w1,)] + V)
lam = 0.7
context = "the"

print(f"\\n--- Bigram Adaptation (Context: '{context}', Lambda: {lam}) ---")
for word in ["market", "company", "government", "bank"]:
    p_gen = prob_add1(gen_bi, gen_ctx, context, word)
    p_dom = prob_add1(dom_bi, dom_ctx, context, word)
    p_adapted = lam * p_dom + (1 - lam) * p_gen
    
    print(f"'{context} {word:10}' | General: {p_gen:.6f} | Domain: {p_dom:.6f} | Adapted: {p_adapted:.6f}")"""
    )
]

make_notebook(
    "Practical 12: Statistical Language Model Adaptation",
    p12_sections,
    "12_languagemodeladaptation.ipynb"
)


# ==============================================================================
# 13_language_model_evaluation_and_smoothing_using_n_gram_models.ipynb
# ==============================================================================
p13_sections = [
    (
        "1 & 2. Setup & Training / Test Corpus Definition",
        "Define controlled training and evaluation test tokens, establishing the reference vocabulary.",
        """import math
from collections import Counter
from nltk.util import ngrams

train_tokens = "i love nlp and i love machine learning".split()
test_tokens = "i love learning".split()
V = len(set(train_tokens))

print("Train Tokens:", train_tokens)
print("Test Tokens :", test_tokens)
print("Vocab Size V:", V)"""
    ),
    (
        "3. Laplace Smoothing Implementation & Perplexity Evaluation (Unigram, Bigram, Trigram)",
        "Implement Add-1 (Laplace) smoothing and compute test set perplexity across Unigram, Bigram, and Trigram language models.",
        """def evaluate_ngram(n):
    ng = Counter(ngrams(train_tokens, n))
    ctx = Counter(ngrams(train_tokens, n - 1)) if n > 1 else None
    
    # Add-1 (Laplace) smoothed probability
    def prob(gram):
        denom = (len(train_tokens) if n == 1 else ctx[gram[:-1]]) + V
        return (ng[gram] + 1) / denom

    # Calculate Perplexity on test set
    test_grams = list(ngrams(test_tokens, n))
    log_sum = sum(math.log(prob(g)) for g in test_grams)
    ppl = math.exp(-log_sum / len(test_grams))
    
    print(f"\\n--- {n}-Gram Model ---")
    print("Counts    :", dict(ng))
    print(f"Perplexity: {ppl:.4f}")

for n in [1, 2, 3]:
    evaluate_ngram(n)"""
    )
]

make_notebook(
    "Practical 13: Language Model Evaluation and Smoothing using N-Gram Models",
    p13_sections,
    "13_language_model_evaluation_and_smoothing_using_n_gram_models.ipynb"
)

print("\\nAll 14 notebooks successfully generated!")
