---
title: "Sentence complexity and length"
---

## Sentence Complexity

### Sentence complexity: Definition

Complexity generally refers to a sentence containing a subordinate clause or clauses. A complex sentence has one independent clause and at least one dependent clause. An independent clause (unlike a dependent clause) can stand alone as a sentence. Sentence complexity has been shown to vary with age (older people produce less complex sentences) while educational level does not appear to be related to complexity, only to vocabulary. Sentence complexity is linked to how easily sentences are understood (text readability) and how accurately they are recalled.

### Sentence complexity: Measures

The NLP Suite implementation of sentence complexity provides four different measures of complexity: _Yngve_ (score and sum) and _Frazier_ (score and sum). The Yngve and Frazier measures are two of the most commonly used measures of sentence complexity.

The script also provides the _sentence length_ in number of words as a measure. Needless to say more complex sentences result in longer sentences, characterized by more than one clause; but not necessarily longer sentences are more complex; think of a list of nouns followed by a verb and perhaps a direct object.

The computation of sentence complexity requires parsing the sentence to obtain its constituency (phrase-structure) tree. The current implementation relies on the constituency parse produced by Stanza (English model).

The way the Yngve and Frazier measures of sentence complexity are computed is well illustrated in Cheung and Kemper (1992) and we reproduce here both their figures and explanations.

“Two Yngve depth measures were determined for each sentence: (a) Maximal Yngve depth is the largest number associated with any word in the sentence, and (b) Total Yngve depth is the sum of all depth counts for each word in the sentence. Maximal Yngve depth was, therefore, a ‘local’ measure that was independent of sentence length, whereas Total Yngve depth was confounded with the number of words in the sentence.”

![](media/TIPS_NLP_Sentence_complexity/01-0002-01.png)

Yngve measures illustrated in Cheung and Kemper (1992).

![](media/TIPS_NLP_Sentence_complexity/01-0003-00.png)

Yngve measures illustrated in Cheung and Kemper (1992).

“Total Frazier node count, were derived from the rules given by Frazier (1985). Figures 3 and 4 illustrate the calculation of the Local Frazier and Total Frazier counts. The Frazier counts were based on a surface phrase structure analysis in which all (nonterminal) nodes in the phrase structure of the sentence were assigned a point value of 1 except for sentence nodes and sentence-complement nodes, which were assigned a point value of 1.5. Counts for each word were then determined by summing up the points assigned to all the nodes dominating each word in the sentence.”

![](media/TIPS_NLP_Sentence_complexity/01-0004-01.png)

Frazier measures illustrated in Cheung and Kemper (1992).

![](media/TIPS_NLP_Sentence_complexity/01-0005-00.png)

Frazier measures illustrated in Cheung and Kemper (1992).

The mean for example for the Frazier depth is calculated by summing the depths of each token in the parse tree and dividing the result by the number of tokens, where tokens are the words in each sentence and all the punctuation marks. For example, the total Frazier depth for the sentence “Miracles thicker than fog on flight of No 10607.” is 11.5: the sentence has 10 tokens (8 words, one number (10607) and one period). So, 11.5/10 = 1.15. For the sentence “We had taken off below take-off speed, we had survived a crashing bounce back to earth, we had smashed through trees, we had nearly rolled over on our back, and then we had survived a crash landing through fire.”, the total Frazier depth is 44; the sentence has 46 tokens (the word “take-off” is split into 3 tokens by the parser “take” “-” “off”). 44/46 = 0.9565, and so on.

### Comparing sentence complexity across documents

To compare syntactic complexity scores across different sets of documents (e.g., different books), Pakhomov et al. recommend using one-way ANOVA with subsequent pairwise post-hoc t-tests using Tukey’s Honestly Significant Differences (HSD) approach to adjust for multiple comparisons.

### Sentence complexity: Visualization

The NLP Suite sentence complexity algorithm writes a csv file with, for each sentence, its length (number of words), Yngve score, Yngve sum, Frazier score and Frazier sum, and a chart of the frequency distribution of the Yngve and Frazier scores.

### Other useful tools

We recommend several other useful tools for understanding how complex a text is.

#### Visualizing the parse tree

Do try visualizing the parse tree with the checkbox “Visualize sentence structure (via dependency tree)” in the Sentence analysis GUI, which draws one tree per sentence.

![](media/TIPS_NLP_Sentence_complexity/01-0006-05.png)

##### Clausal analysis

Sentence complexity fundamentally depends upon how a sentence is structured in clauses. Run Clause analysis in the CoNLL table analyzer to see how a text organizes its sentences.

#### Text readability

The option Sentence/text readability (via textstat) provides several measures of readability, in terms of how many years of formal education it takes to understand a text, starting from grade 1 (of the American education system).

#### Unusual words

Unusual words (and not just because a word is misspelled) do not contribute to sentence complexity at the syntactical level but they do contribute to text readability at the semantic level. Run Unusual words (via NLTK) to get a list of unusual words in your documents.

### References

- Cheung, H. and S. Kemper (1992). “Competing complexity metrics and adults’ production of complex sentences.” _Applied Psycholinguistics_. 13:53-76.

- Frazier, L. (1985). “Syntactic complexity.” In D. R. Dowty, L. Karttunen, & A. M. Zwicky (Eds.), _Natural language parsing: Psychological, computation, and theoretical perspectives_ (pp.129-189). Cambridge: Cambridge University Press.

- Pakhomov, S., Chacon, D., Wicklund, M., Gundel, J. (2011). “Computerized Assessment of Syntactic Complexity in Alzheimer’s Disease: A Case Study of Iris Murdoch’s Writing.” _Behavior Research Methods_, 43(1):136-144.

- Yngve, V. (1960). “A model and a hypothesis for language structure.” _Proceedings of the American Philosophical Society_, 104, 444-466.

## Sentence Length

### Sentence length: Definition

Sentence length is measured in number of tokens: words, punctuation marks, numbers. Sentence length is often linked to sentence complexity and text readability. While complexity, as measured for instance by the number of different clauses in a sentence, is likely to result in longer sentences, the contrary is not necessarily true. Not all longer sentences are complex or unreadable. There is nothing too complex about a sentence made up of a long string of nouns with a verb. One thing, however, is for sure: sentence length has been steadily declining over the last century to the current average sentence length of less than 20 words. As John O’Hayre writes in his _Gobbledygook Has Gotta Go_ (1966):

> It’s not unusual to find sentences of 75 or 100 words in Winston Churchill’s writings, yet he is considered one of the great writers of the last half century. It isn’t fair, then, to arbitrarily impose a rigid word-count on any writer. Neither is it fair for the writer to ignore the great gobs of research which show that the average reader today, whether a high school or a college graduate, overwhelmingly prefers to read sentences that average out at around 20 words.

### References

- O’Hayre, John. 1966. _Gobbledygook Has Gotta Go_. Washington, D.C.: U.S. Government Printing Office No. 0-206141.

## Computerized Linguistic Analysis System (CLAS)

The [Computerized Linguistic Analysis System (CLAS)](http://web.archive.org/web/20200225130250/http://rxinformatics.umn.edu:80/clas.html) (archived copy; the University of Minnesota site is gone) is designed to evaluate written language output for syntactic complexity. So far, three approaches to measuring complexity have been implemented: Yngve, Frazier and Syntactic Dependency Length. The current implementation relies on the output of the Stanford PCFG Parser (2011-06-08 release) ([the Stanford Parser page](http://web.archive.org/web/20261013021602/https://nlp.stanford.edu/software/lex-parser.shtml)). The parser uses a PCFG grammar trained on a Wall Street Journal corpus (wsjPCFG.gz). CLAS is a separate program that the NLP Suite does not run. The Suite’s own Sentence complexity option (Sentence analysis GUI) computes Yngve and Frazier scores from a Stanza constituency parse; see the TIPS Sentence complexity.

**The CLAS tool may encounter errors in processing files with a blank line at their end. If this is your case, please, open the file with a text editor and delete the last blank line.**

**Output paths with spaces in them may also cause the CLAS tool to fail exporting the output. Please, always make sure that the selected output folder path does not contain spaces.**

To compare syntactic complexity scores across different sets of documents (e.g., different books), Pakhomov et al. recommend using one-way ANOVA with subsequent pairwise post-hoc t-tests using Tukey’s Honestly Significant Differences (HSD) approach to adjust for multiple comparisons.

Fdepth (Frazier) and Ydepth (Yngve) represent something very different from syntactic dependency length and it may not be surprising if they point in opposite directions.

In the CLAS output file, the denominator for the mean scores is not provided by CLAS. The mean for example for the Fdepth is calculated by summing up the depths of each token in the parse tree (totalFdepth) and dividing by the number of tokens. The number of tokens, unfortunately is also not given by the CLAS output. It is basically the number of words in each sentence plus all the punctuation marks. For example, the total_Fdepth for the sentence “Miracles thicker than fog on flight of No 10607.” is 11.5: the sentence has 10 tokens (8 words, one number (10607) and one period). So, 11.5/10 = 1.15 - mean_Fdepth. For the sentence “We had taken off below take-off speed, we had survived a crashing bounce back to earth, we had smashed through trees, we had nearly rolled over on our back, and then we had survived a crash landing through fire.”, the total_Fdepth is 44 and the sentence has 46 tokens (the word “take-off” is split into 3 tokens by the parser “take” “-” “off”). 44/46 = 0.9565 - mean_Fdepth, and so on.

Syntactic dependency mean is calculated yet differently - the sum of all dependency lengths is divided by the total number of dependencies (again, that denominator is not printed out to the CLAS output). If you trust CLAS calculations, you can get the number of dependencies by simply dividing total_SynDepLen by mean_SynDepLen. For sentence “We had taken off below take-off speed, we had survived a crashing bounce back to earth, we had smashed through trees, we had nearly rolled over on our back, and then we had survived a crash landing through fire.”, this would be 158/4.9375 = 32 dependencies. CLAS uses a version of the Stanford CoreNLP parser, so the number of dependencies may not match with, for instance, a png graph of dependency tree.

![](media/TIPS_NLP_Sentence_complexity/03-0002-00.png)

Note that some of the dependencies in this graph (too wide to print legibly here) are super long - there is one that’s about 32 tokens long (number of tokens found in between). This may lead to a large complexity number on this sentence. Because the independent clauses are separated with commas, the parser “thinks” that for example the conjunction “and” in “and then we had survived” joins “taken” and “survived”. The way this sentence is put together, the independent clauses separated by commas are treated essentially as “concepts”  - might as well be a bunch of noun phrases. In that sense, this is indeed a **very** complex sentence to process but it masquerades in a syntactic structure that appears to be deceptively simple but is really not!

A more detailed description of the CLAS system along with results of an experiment involving the analysis of Iris Murdoch’s writings can be found in this publication:

Pakhomov, S., Chacon, D., Wicklund, M., Gundel, J. (2011). Computerized Assessment of Syntactic Complexity in Alzheimer’s Disease: A Case Study of Iris Murdoch’s Writing. _Behavior Research Methods_, 43(1):136-144.

Additional information on these measures and their use in dementia research can be found here:

Roark, B., Mitchell, M., & Hollingshead, K. (2007). Syntactic complexity measures for detecting Mild Cognitive Impairment. Paper presented at the ACL 2007 Workshop on Biomedical Natural Language Processing (BioNLP), Prague, Czech Republic.

CLAS has been recently (June 19, 2011) refactored. The system still uses the Apache UIMA platform; however, the refactored code now relies on three more open source projects that make it easier to work with UIMA:

1. [uimaFIT](https://uima.apache.org/uimafit.html)

2. [ClearTK](https://github.com/ClearTK/cleartk)

3. [BioMedICUS](https://github.com/nlpie/biomedicus)

**Make sure that sentences are marked with a period followed by a space or CLAS will fail.** CLAS uses a probabilistic sentence detection algorithm which tends to be fairly accurate if the sentence boundaries are more or less clear. The output directory (./example/output/) will be populated with two output files for each input file - .xmi and .dat file. The xmi file contains all annotations (e.g., tokens, sentence boundaries, POS, etc.) in a serialized form. These xmi files are readable with tools that come with the Unstructured Information Management Architecture (UIMA). In particular, the UIMA CAS Visual Debugger can be used to read in the xmi files and visualize annotations and features.

The .dat files written to the output directory are pipe-delimited tables that contain the values of the measurements made during parsing. The first row contains the variable names. Here is the format and the meaning of the labels:

```
sentenceID|sentence_text|num_clauses|mean_Fdepth|total_Fdepth|mean_Ydepth|total_Ydepth|mean_SynDepLen|total_SynDepLen|noun_count|adj_count|adverb_count|verb_count|det_count|conj_count|prep_count|properN_count
```

- sentenceID - numerical id (integer) of the sentence in the order of appearance
- sentence_text - text of the sentence
- num_clauses - number of “S” nodes in the parse tree
- mean_Fdepth - mean of Frazier depth scores on individual tokens
- total_Fdepth - sum of Frazier depth scores on individual tokens
- mean_Ydepth - mean of Yngve depth scores on individual tokens
- total_Ydepth - sum of Yngve depth scores on individual tokens
- mean_SynDepLen - mean of syntactic dependency lengths in the dependency parse
- total_SynDepLen - sum of syntactic dependency lengths in the dependency parse
- noun_count - raw count of nouns
- adj_count - raw count of adjectives
- adverb_count - raw count of adverbs
- verb_count - raw count of verbs
- det_count - raw count of determiners
- conj_count - raw count of conjunctions
- prep_count - raw count of prepositions
- properN_count - raw count of proper nouns

The output files can be read into R statistical software package using the following command executed from an R console window:

`data <- read.table("./example/output/001.txt.dat", header=TRUE, sep="|")`

To view the results you should import the “.dat” file in Excel selecting File, Open and following the steps below.

First choose to import the data from delimited file. Then select the delimiter used, the pipe character in this case “|”.

![](media/TIPS_NLP_Sentence_complexity/03-0004-00.png)

![](media/TIPS_NLP_Sentence_complexity/03-0005-00.png)

![](media/TIPS_NLP_Sentence_complexity/03-0005-01.png)
