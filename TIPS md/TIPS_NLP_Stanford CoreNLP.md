---
title: "Stanford CoreNLP: the parser, languages, speed and accuracy, memory"
---

## What is a parser?

In Natural Language Processing (NLP) a parser is used to determine the syntactic structure of a text by analyzing its constituent words based on an underlying grammar of the language of the text (e.g., English). A parser would automatically figure out, for instance, the structure of the sentence “Tom ate an apple” assigning each word in the sentence its proper syntactic label.

![](media/TIPS_NLP_Stanford_CoreNLP/01-0001-04.png)

As we read on the [Stanford CoreNLP website](http://web.archive.org/web/20261013021602/https://nlp.stanford.edu/software/lex-parser.shtml), parsers’ “development was one of the biggest breakthroughs in natural language processing in the 1990s.”

### Freeware open-source parsers

There are several available freeware opensource parsers (e.g., [GATE](https://gate.ac.uk/); [Apache OpenNLP](https://opennlp.apache.org/); [NLTK](http://www.nltk.org/)). See [NLP packages: CoreNLP, spaCy, Stanza and more](<TIPS_NLP_NLP software options.pdf>).

Stanford CoreNLP is a leader in freeware, open source NLP tools ([the Stanford Parser page](http://web.archive.org/web/20261013021602/https://nlp.stanford.edu/software/lex-parser.shtml)).

## The Stanford CoreNLP parsers

Stanford CoreNLP provides different parsing options depending upon the users’ needs: Probabilistic Context Free Grammar (PCFG), the recommended default for English, Shiftreduce constituency parser, Neural-network dependency parser ([the Stanford Parser page](http://web.archive.org/web/20261013021602/https://nlp.stanford.edu/software/lex-parser.shtml)).

The NLP Suite implements two types of CoreNLP parsers:

1. _Probabilistic Context Free Grammar_ (PCFG), the recommended default parser for the English language, first described in Klein and Manning (2003)

2. _Neural-network dependency parser_, a high-performance dependency parser powered by a neural network, first described in Chen and Manning (2014) ([CoreNLP's dependency parser](https://stanfordnlp.github.io/CoreNLP/depparse.html)).

The parsers are constantly updated ([CoreNLP's parser page](https://stanfordnlp.github.io/CoreNLP/parse.html)).

### System requirements

The parser requires a reasonable amount of memory (at least 100MB to run as a PCFG parser on sentences up to 40 words in length; typically around 500MB of memory to be able to parse similarly long typical-of-newswire sentences using the factored model).

#### Java

Stanford CoreNLP is an NLP package written in Java. The NLP Suite downloaded as a zip (Windows or Mac) includes Java, so you need nothing more. Only when running the NLP Suite from source code do you need to install the **freeware** Java on your machine (see [Installing Java](<TIPS_NLP_Running from source.pdf>)).

When running from source code, install Java 17, for instance from [adoptium.net](https://adoptium.net). If Java cannot be started, the NLP Suite tells you so when you run Stanford CoreNLP.

## Input

The Stanford CoreNLP parser takes in input a single text file or a set of text files in a directory.

## Output: The CoNLL table

In output the script produces a JSON file that the NLP Suite Python 3 algorithm reprocesses in a CoNLL table with the following 9 fields: ID, Form, Lemma, POS, NER (23 classes), Head, DepRel, Deps, Clause Tag (empty with the neural-network parser). For convenience, the NLP Suite Python 3 algorithms automatically add the following fields: Record ID, Sentence ID, Document ID, Document (the INPUT filename), and Date (if the filename embeds a date; e.g., The New York Times_12-11-2020).

Here is what the output CoNLL table for the story of _The Three Little Pigs_ in csv format looks like.

![](media/TIPS_NLP_Stanford_CoreNLP/01-0003-02.png)

### The neural-network dependency parser and clausal tags

The neural-network parser does not produce clausal tags. The column will be empty in the CoNLL table.

### Faulty results?

NLP parsers are far from perfect, although they are getting better and better at 95% accuracy.

**But… if you suspect that the NLP Suite implementation of Stanford CoreNLP may have given faulty results for some sentences, you can test those sentences directly on the [Stanford CoreNLP online demo](https://stanfordnlp.github.io/CoreNLP/demo.html).**

## References

- Chen, Danqi and Christopher D. Manning. 2014. “A Fast and Accurate Dependency Parser using Neural Networks.” _Proceedings of EMNLP 2014_.

- Klein, Dan and Christopher D. Manning. 2003. “Accurate Unlexicalized Parsing.” _Proceedings of the 41st Meeting of the Association for Computational Linguistics_, pp. 423-430.

- Manning, Christopher D., Mihai Surdeanu, John Bauer, Jenny Finkel, Steven J. Bethard, David McClosky. 2014. “The Stanford CoreNLP Natural Language Processing Toolkit.” _Proceedings of the 52nd Annual Meeting of the Association for Computational Linguistics: System Demonstrations_, pp. 55-60.

See also [NLP packages: CoreNLP, spaCy, Stanza and more](<TIPS_NLP_NLP software options.pdf>) and [The CoNLL table](<TIPS_NLP_Stanford CoreNLP CoNLL table.pdf>).

## Supported languages

While Stanford CoreNLP works in its standard version for the English language, it also supports other languages ([CoreNLP's page on other languages](https://stanfordnlp.github.io/CoreNLP/human-languages.html)): Arabic, Chinese, French, German, Hungarian, Italian, Spanish. (French is not yet offered in the Parser & language setup menu for Stanford CoreNLP.)

Not all NLP annotators are available for every language, as shown in the following table.

![](media/TIPS_NLP_Stanford_CoreNLP/02-0001-05.png)

## Language models

For each supported language other than English, a language pack (model jar) must be downloaded from [CoreNLP's page on other languages](https://stanfordnlp.github.io/CoreNLP/human-languages.html) and moved to the main Stanford CoreNLP folder. Download the jar whose version matches your Stanford CoreNLP version (e.g., 4.5.4 models for CoreNLP 4.5.4); the versions in the table below are only an example. The NLP Suite offers to open the download page when the language pack is missing.

![](media/TIPS_NLP_Stanford_CoreNLP/02-0002-02.png)

## Stanford CoreNLP Performance and Accuracy in Comparative Perspective

### Comparative analysis of NLP packages

#### Analyses based on tokenization and POS tagging

Al Omran and Treude (2017) carried out a systematic analysis of some 232 software engineering conference papers between 2011 and 2015 that contained the words “natural language.” Only 33 papers mentioned the specific library/package used. Of those, the majority use the Stanford CoreNLP library, but “not a single paper … included a thorough justification … of … their choice of NLP library.”

Their analyses are based on **tokenization and POS tagging for different collections of text data**.

Al Omran and Treude (2017) conclude: “the choice of the best NLP library depends on the task and the source.” “spaCy provides the best overall performance on the data that we used in our experiments,” “the best choice of an NLP library depends on which part of the NLP pipeline [i.e., which specific tool] is going to be employed.”

#### Analyses based on parsers

In a comparative analysis of different parsers, Choi et al. (2015) argue that different parsers achieve different levels of accuracy depending upon sentence well-formedness, average sentence length and standard deviation, and different types of “noisy text.” Al Omran and Treude (2017), in their comparative analysis of different NLP packages, argue that different NLP packages perform differently for different NLP tasks depending upon the corpus to be analyzed.

spaCy is substantially faster than many other libraries; a conclusion also supported by Choi et al. 2015.

### Why Stanford CoreNLP

We first chose the Stanford CoreNLP package for the following reasons.

1. Stanford CoreNLP fares well for its popularity among NLP packages (Al Omran and Treude 2017), albeit with no justification.

2. It is _always_ included as one of the contenders in any comparative analysis of specific NLP tools with overall comparable performance (POS tagger: Xue and Zhang 2020; NER tagger: Atdağ and Labatut 2013; Dlugolinsky et al. 2013; Reshmi and Balakrishnan 2018; Dawar et al. 2019; Shelar et al. 2020; parser: Choi et al. 2015; coreference resolution: Beheshti et al. 2017; NLP packages: Al Omran and Treude 2017).

3. Stanford CoreNLP NER for Person, Location, and Organization give comparatively better performance even with poor-quality OCRed texts (e.g., Rodriquez et al. 2012; Ruokolainen and Kettunen 2020).

4. Stanford CoreNLP also offers very useful tools beyond the basic lemmatizing, POS, NER, and basic parser, such as OpenIE relation extractor or the sentiment analysis, coreference resolution, gender, and quote annotators.

The NLP Suite now also runs Stanza and spaCy, and Stanza, which needs no Java, is the default package for new users. You can choose the package in the Parser & language setup (Stanford CoreNLP, Stanza, spaCy or spaCy (transformer)).

#### CoreNLP POS tagger accuracy

In a comparative analysis of seven POS taggers, Xue and Zhang (2020) found that Stanford CoreNLP outperformed all others in their experiment. Notwithstanding, the Stanford CoreNLP POS tagger’s performance has been shown to vary with the type of corpus analyzed. It achieves close to **97%** accuracy on _Wall Street Journal_ data (Toutanova et al. 2003). Accuracy drops to **85.85%** on _Twitter_ data (Gimpel et al. 2011) and to **74.3%** accuracy on a variety of texts that use _African American Vernacular English_ (Jørgensen et al. 2016).

#### CoreNLP NER (Named Entity Recognition) accuracy

Accurate identification of NER (Named Entity Recognition) tags has become crucial in several downstream applications. Geocoding, for instance, is based on accurate NER tags for locations.

The identification of persons and organizations requires accurate NER tags for Knowledge graphs systems (e.g., DBpedia or YAGO). Similarly for numbers, such as telephone numbers.

Several comparative analyses of Stanford CoreNLP NER performance put the tool among the top performers (Rodriquez et al. 2012; Atdağ and Labatut 2013; Mishra et al. 2020). But whichever tool one uses, accuracy deteriorates with unclean names (e.g., non-capitalized Persons, Organizations or Locations; Mishra et al. 2020).

#### CoreNLP parser accuracy and performance

In a comparative analysis of the performance of ten different dependency parsers in terms of speed and accuracy, Choi et al. (2015) show that Stanford CoreNLP’s parser is well within the narrow range of all other packages, ultimately depending upon specific tool and corpus.

#### CoreNLP coreference resolution

Comparative analyses of coreference resolution approaches show that the Stanford CoreNLP coreference resolution algorithm performs among the best (e.g., Beheshti et al. 2017).

### New kids on the block

#### spaCy (2015)

spaCy was first released in 2015; a package developed by Matthew Honnibal in Python and Cython. In all comparative analyses, spaCy is ranked as a formidable NLP newcomer, particularly for speed (Choi et al. 2015; Al Omran and Treude 2017; Qi et al. 2020). In Choi et al.’s experiments (2015), spaCy parses 755 sentences per second compared to ClearNLP 555 and CoreNLP 465; 13,963 tokens per second (10,271 and 8,602). spaCy also outperforms competitors as an NER tagger (Shelar et al. 2020) and parser (Choi et al. 2015).

#### Stanza (2019/2020)

Stanza is a new NLP Python package released by the Stanford NLP Group. Released in 2019 with the name StanfordNLP, it took the name Stanza a year later (Qi et al. 2020). Compared to the 7 languages that the Stanford CoreNLP Java version supports, Stanza supports 66 different languages. In Qi et al.’s performance comparison (2020) with spaCy and FLAIR, Stanza outperforms both in accuracy but, as the authors acknowledge, “Stanza’s extensive use of accurate neural models makes it take significantly longer than spaCy to annotate text.”

### Issues affecting accuracy

The following issues have been shown to affect performance and accuracy.

1. **_Training corpora_** (e.g., Stanford CoreNLP _Wall Street Journal_ vs. NLTK wider training data);

2. **_Sentence length_** (for all packages, performance and accuracy decline rapidly with longer sentences; Choi et al. 2015);

3. **_Sentence well-formedness_**;

4. **_Noisy text_**.

### References

- Al Omran, F., A. Nasser, and C. Treude. 2017. “Choosing an NLP library for analyzing software documentation: a systematic literature review and a series of experiments.” _Proceedings of the 2017 IEEE/ACM 14th International Conference on Mining Software Repositories_, pp. 187–197.

- Atdağ, S. and V. Labatut. 2013. “A comparison of named entity recognition tools applied to biographical texts.” _2nd International Conference on Systems and Computer Science (ICSCS)_ 228–33. doi:10.1109/IcConSCS.2013.6632052

- Beheshti, S.-M.-R., B. Benatallah, S. Venugopal, S. H. Ryu, H. R. Motahari-Nezhad, and W. Wang. 2017. “A systematic review and comparative analysis of cross-document coreference resolution methods and tools.” _Computing_, 99:313–349 DOI 10.1007/s00607-016-0490-0

- Choi, J. D., J. Tetreault, and A. Stent. 2015. “It Depends: Dependency Parser Comparison Using a Web-based Evaluation Tool.” _Proceedings of the 53rd Annual Meeting of the Association for Computational Linguistics and the 7th International Joint Conference on Natural Language Processing_, pages 387–396, Beijing, China, July 26-31, 2015.

- Dawar, K., A. J. Samuel, and R. Alvarado. 2019. “Comparing topic modeling and named entity recognition techniques for the semantic indexing of a landscape architecture textbook.” _Systems and Information Engineering Design Symposium (SIEDS)_, Charlottesville, VA, IEEE.

- Dlugolinsky, S., M. Ciglan, and M. Laclavík. 2013. “Evaluation of named entity recognition tools on microposts.” _IEEE 17th International Conference on Intelligent Engineering Systems_ 197–202. doi: 10.1109/INES.2013.6632810.

- Gimpel, K., Schneider, N., O’Connor, B., Das, D., Mills, D., Eisenstein, J., Heilman, M., Yogatama, D., Flanigan, J. and Smith, N. A. 2011. Part-of-speech tagging for twitter: Annotation, features, and experiments. In _Proceedings of the 49th Annual Meeting of the Association for Computational Linguistics: Human Language Technologies: short papers, vol. 2. Association for Computational Linguistics_, pp. 42–7.

- Jørgensen, A., Hovy, D. and Søgaard, A. 2016. “Learning a POS tagger for AAVE-like language.” In _Proceedings of NAACL-HLT_. San Diego, CA, USA, pp. 1115–20.

- Mishra, S., S. He, and L. Belli. 2020. “Assessing Demographic Bias in Named Entity Recognition.” _arXiv_:2008.03415v1 [cs.CL] 8 Aug 2020.

- Qi, P., Y. Zhang, Y. Zhang, J. Bolton, and C. D. Manning. 2020. “Stanza: A Python Natural Language Processing Toolkit for Many Human Languages.” _arXiv_:2003.07082v2 [cs.CL] 23 Apr 2020.

- Reshmi, S., and K. Balakrishnan. 2018. “Enhancing Inquisitiveness of chatbots through NER integration.” International Conference on Data Science and Engineering (ICDSE). doi: 10.1109/ICDSE.2018.8527788.

- Rodriquez, K. J., M. Bryant, T. Blanke, and M. Luszczynska. 2012. “Comparison of named entity recognition tools for raw OCR text.” Proceedings of KONVENS 410–14. doi:10.13140/2.1.2850.3045

- Ruokolainen, T. and K. Kettunen. 2020. “Name the Name – Named Entity Recognition in OCRed 19th and Early 20th Century Finnish Newspaper and Journal Collection Data.” _Proceedings of DHN2020_, Riga, March 2020.

- Shelar, H., G. Kaur, N. Heda, and P. Agrawal. 2020. “Named Entity Recognition Approaches and Their Comparison for Custom NER Model.” _Science & Technology Libraries_, 39:3, 324-337, DOI: 10.1080/0194262X.2020.1759479.

- Toutanova, K., D. Klein, C. D. Manning, and Y. Singer. 2003. Feature-rich part-of-speech tagging with a cyclic dependency network. In: _Proceedings of the 2003 Conference of the North American Chapter of the Association for Computational Linguistics on Human Language Technology, vol. 1_. Association for Computational Linguistics. Edmonton, Alberta, Canada, pp. 173–80.

- Xue, X. and J. Zhang. 2020. “Evaluation of Seven Part-of-Speech Taggers in Tagging Building Codes: Identifying the Best Performing Tagger and Common Sources of Errors.” _ASCE Library_. Construction Research Congress 2020: Computer Applications (pp. 498–507).

## Stanford CoreNLP and Memory Issues

In the Stanford CoreNLP GitHub website we read ([Understanding memory and time usage](https://stanfordnlp.github.io/CoreNLP/memory-time.html)):

“**People not infrequently complain that Stanford CoreNLP is slow or takes a ton of memory.** In some configurations this is true. In other configurations, this is not true….”

See also Christopher Manning’s advice at [Stack Overflow](https://stackoverflow.com/questions/29352149/stanford-parser-out-of-memory)

### Where does all the memory go when using Stanford CoreNLP?

There are three big places that memory goes:

1. Large machine learning models (mainly arrays and maps of Strings for features and floats or doubles for parameters) which are stored in memory (**annotator type matters!**)

2. The annotated document that is stored in memory (**document size matters!**)

3. Very large data structures in memory that are used by some NLP algorithms (**sentence size matters!**)

#### Secret number 1 for memory problems: The annotator you choose matters

**“How slow and memory intensive CoreNLP is depends on the annotators you choose.** This is the first rule. … Of course, sometimes the choices that are fast and memory efficient aren’t the choices that produce the highest quality annotations. Sometimes you have to make trade-offs.”

“Some uses of CoreNLP don’t need much time or space. It can just tokenize and sentence split text using very little time and space. It can do this on the sample text while giving Java just 20MB of memory…. So, the first thing to know is that **CoreNLP will be slow and take a lot of memory if and only if you choose annotators and annotation options that are slow and use a lot of memory**.”

**Currently, the largest models in the default pipeline are the neural networks for statistical coreference.**

The shift-reduce constituency parser also has very large models. If you run without them, you can annotate the sample document in 2GB of RAM. … But once you include coreference … then the system really needs 4GB of RAM for this document (and if you run constituency parsing and coreference on a large document, you can easily need 5–6GB of RAM).

**So… if a parser blows up your memory, a better way to lessen memory use is to use a different parser.**

##### The Java memory grabber

**Java is the main culprit in gobbling up memory.** “Strings are internally memory-expensive in Java. Each token is represented as an Object, which stores various token attributes, such as token offsets, which are themselves represented as Objects.” **These Java tasks use up plenty of memory.**

#### Secret number 2 for memory problems: Limit document size

“A whole “document” is represented in memory while processing it. Therefore, if you have a large file, like a novel, the next secret to reducing memory usage is to not treat the whole file as a “document”. **Process a large file a piece, say a chapter, at a time, not all at once.”**

#### Secret number 3 for memory problems: Limit sentence size

The Stanford CoreNLP traditional englishPCFG.ser.gz constituency parsing takes memory space proportional to the square of the longest sentence length, with a large constant factor. “Parsing sentences that are hundreds of words long will take additional gigabytes of memory just for the parser data structures. **The easiest fix for that is just to not parse super-long sentences.** You can do that with a property like: **-parse.maxlen** 70. This can be a fine solution for something like web pages or newswire, where anything over 70 words is likely a table or list or something that isn’t a real sentence. However, it is unappealing for James Joyce: Several of the sentences in Chapter 13 are over 100 words but are well-formed, proper sentences. For example, here is one of the longer sentences in the chapter:

Her griddlecakes done to a goldenbrown hue and queen Ann’s pudding of delightful creaminess had won golden opinions from all because she had a lucky hand also for lighting a fire, dredge in the fine selfraising flour and always stir in the same direction, then cream the milk and sugar and whisk well the white of eggs though she didn’t like the eating part when there were any people that made her shy and often she wondered why you couldn’t eat something poetical like violets or roses and they would have a beautifully appointed drawingroom with pictures and engravings and the photograph of grandpapa Giltrap’s lovely dog Garryowen that almost talked it was so human and chintz covers for the chairs and that silver toastrack in Clery’s summer jumble sales like they have in rich houses.

Nevertheless, in general, very long sentences blow out processing time and memory. One thing to be aware of is that CoreNLP currently uses simple, heuristic sentence splitting on sentence terminators like ‘.’ and ‘?’. If you are parsing “noisy” text without explicit sentence breaks – this often happens if you parse things like tables or web pages – you can end up with “sentences” more than 500 words long, which it isn’t even useful to try to parse. You should either clean these up in data preprocessing or limit the sentence length that annotators try to process. Several annotators support a maximum sentence length property and will simply skip processing of longer sentence. The most commonly useful of these is **parse.maxlen** but there is also **kbp.maxlen**, **ner.maxlen**, and **pos.maxlen**.”

## Find out how much memory your computer has

**The NLP Suite automatically checks the memory installed on your computer when you run Stanford CoreNLP, and warns you if it is under 10 GB.** The memory CoreNLP may use is set with the Memory slider in the Parser & language setup GUI (1 to 16 GB; 4 GB by default). You can check your computer’s memory yourself following these instructions. **8GB of memory may not be enough to run some of the more resource-demanding annotators (e.g., parser) on large files.**

### Mac

#### Via command line

Open the Terminal and type:

```bash
system_profiler SPHardwareDataType | grep "Memory:"
```

The answer is the memory installed:

```
      Memory: 8 GB
```

##### Via About This Mac pane

1. Click the Apple menu in the top left corner of the screen.

2. Select About This Mac. The window shows the Memory installed (e.g., 16 GB).

### Windows

#### Via command line

In the command prompt type:

```
systeminfo | findstr /C:"Total Physical Memory"
```

The answer looks like this:

```
Total Physical Memory:     16,243 MB
```

16,243 MB is about 15.9 GB (16,243 ÷ 1,024), i.e., a computer sold as 16 GB.

#### Via Windows Start menu

Click on the Windows Start menu and type in System Information. A list of search results pops up, among which is the System Information utility. Click on it. Scroll down to Installed Physical Memory (RAM) and see how much memory is installed on your computer.

You will see in a long list of items:

| Item | Value |
|---|---|
| Installed Physical Memory (RAM) | 16.0 GB |
| Total Physical Memory | 15.9 GB |
| Available Physical Memory | 2.98 GB |
| Total Virtual Memory | 19.2 GB |
| Available Virtual Memory | 2.66 GB |

## Java

The NLP Suite downloaded for Windows or Mac comes with its own 64-bit Java runtime. If you run it from source code, install a 64-bit Java 17 from [Eclipse Temurin](https://adoptium.net/temurin/releases/?version=17).

### Display heap size settings

Go to command line and type

Mac:

    java -XX:+PrintFlagsFinal -version | grep HeapSize

Windows:

    java -XX:+PrintFlagsFinal -version | findstr HeapSize

#### Setup Java heap size options

In the NLP Suite you do not need to do this: set the maximum memory for Stanford CoreNLP with the Memory slider in the Parser & language setup GUI. For other Java programs:

    set JAVA_OPTS="-Xms256M -Xmx1024M"

(-Xms the minimum, -Xmx the maximum; replace M, megabytes, with G for gigabytes).

### Recommendations about heap size

It is recommended to increase the Java heap space only up to one-half of the total RAM available on the server. Increasing the Java heap space beyond that value can cause performance problems. For example, if your server has 16 GB of RAM available, then the maximum heap space you should use is 8 GB.

Initial heap size is 1/64th of the computer's physical memory or reasonable minimum based on platform (whichever is larger) by default. The initial heap size can be overridden using -Xms. Maximum heap size is 1/4th of the computer’s physical memory by default.

Use -Xmx to specify the maximum heap size.

Use -Xms to specify the initial Java heap size.

Use -Xss to set the Java thread stack size.

Use the arguments -Xms\<number>M -Xmx\<number>M. Change M to  G for indicating Megs and Gigs of bytes respectively. -Xms indicates the minimum and -Xmx the maximum.
