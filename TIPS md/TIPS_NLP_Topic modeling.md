---
title: "Topic modeling"
---

A topic-modeling tool takes a text corpus and looks for patterns in the use of words. For large amounts of text, topic modeling provides a quick way to get “the lay of the land”, to get a sense of what the corpus is all about. This “**distant reading**” of a corpus is not a substitute for “**close reading**”, but it is a good start, like statistics’ EDA (Exploratory Data Analysis).

Topic models are computer programs that extract topics from texts. A **topic**, for these computer programs, is a list of words that occur in statistically meaningful ways. A **text** can be anything: a novel, a university mission statement, a newspaper editorial, an email, a blog post, a book chapter, a journal article, a diary entry. This text is unstructured, i.e., it does not contain any computer-readable annotations (tags) that tell the computer the semantic meaning of the words in the text.

There are many different topic-modeling programs available; MALLET, written in Java, is one of the best known ones, albeit its development has now been abandoned by its developers, for a different approach. Gensim is a Python-based topic-modeling tool. BERTopic builds topics from BERT sentence embeddings rather than word counts; the NLP Suite offers all three (via BERTopic, via MALLET, via Gensim).

Topic Modeling and LDA are often cited together. But LDA is a special case of topic modeling created by David Blei et al. in 2002. Among the many topic modeling approaches, LDA is by far the most popular. The myriad variations of topic modeling have resulted in an alphabet soup of techniques and programs to implement them that might be confusing or overwhelming to the uninitiated; ignore them for now. They all work in much the same way. Both MALLET and Gensim use LDA.

MALLET also uses an implementation of Gibbs sampling, a statistical technique meant to quickly construct a sample distribution, to create its topic models.

## Your Corpus

You want to put everything you wish to topic model into a single folder. This folder needs **not** be inside the MALLET directory, and its path may contain blanks (spaces).

Your texts should be in **.txt format** (that is, you create them with Notepad, or in Word choose Save As → Plain Text).

What should your text files contain? It all depends upon the kind of analyses you want to carry out. Do you want to explore topics at a paragraph by paragraph level? Then each txt file should contain one paragraph. Things like page numbers or other identifiers can be indicated in the name you give the file, e.g., pg32_paragraph1.txt. If you are working with a diary, each text file might be a single entry, e.g., april_25_1887.txt. **Note that when naming folders or files, do not leave spaces in the name. Instead use underscores to represent spaces**. If the texts that you are interested in are on the web, you might be able to automate this process.

## Chronologically-ordered Corpus

With a corpus of text files arranged in chronological order (e.g., 1.txt is earlier than 2.txt), then you can graph this output in your spreadsheet program, and begin to see changes over time (see Robert Nelson _[Mining the Dispatch](http://dsl.richmond.edu/dispatch/)_).

![](media/TIPS_NLP_Topic_modeling/01-0002-07.png)

## Software Options

### R

R provides a topic-modeling algorithm (Structural Topic Modeling) that takes advantage of a date embedded in the filename as metadata (e.g., The New York Times_8-9-1999) to construct dynamic topics that may change over time.

### Stanford Topic Modeling Toolbox

The Stanford Topic Modeling Toolbox ([TMT](http://web.archive.org/web/20210308175018/https://nlp.stanford.edu/software/tmt/tmt-0.4/), archived) brings topic modeling tools to social scientists and others who wish to perform analysis on datasets that have a substantial textual component. The toolbox features the ability to:

![](media/TIPS_NLP_Topic_modeling/01-0003-03.png)

- Import and manipulate text from cells in Excel and other spreadsheets.

- Train topic models (LDA, Labeled LDA, and PLDA _new_) to create summaries of the text.

- Select parameters (such as the number of topics) via a data-driven process.

- Generate rich Excel-compatible outputs for tracking word usage across topics, time, and other groupings of data.

**“TMT was written during 2009-10 in what is now a very old version of Scala, using a linear algebra library that is also no longer developed or maintained.”**

### Gensim

Gensim is a Python-based topic-modeling LDA algorithm ([this Gensim tutorial](https://www.machinelearningplus.com/nlp/topic-modeling-gensim-python/)). Gensim will display dynamic topic results as an html file. Since it is not easy to install Gensim, we created a Python algorithm for you.

![](media/TIPS_NLP_Topic_modeling/01-ldavis.png)

### MALLET

For an easy tutorial on MALLET, see the online document by Shawn Graham, Scott Weingart, and Ian Milligan [Getting Started with Topic Modeling and MALLET](http://programminghistorian.org/lessons/topic-modeling-and-mallet) from which some of this documentation was taken.

## MALLET Options

You can specify a number of different options in MALLET. The NLP Suite runs MALLET with its default options (plus stopword removal and a fixed random seed), except for the two you can set in the GUI: Number of topics (default 20) and Optimize topic intervals (on by default). To set other options, run MALLET from the command prompt.

### Number of Topics

How do you know the number of topics to search for? Is there a natural number of topics? What we have found is that one has to run the train-topics with varying numbers of topics to see how the composition file breaks down. If we end up with the majority of our original texts all in a very limited number of topics, then we take that as a signal that we need to increase the number of topics; the settings were too coarse. There are computational ways of searching for this, including using MALLET’s hlda command, but for the reader of this tutorial, it is probably just quicker to cycle through a number of iterations (but for more see Griffiths, T. L., & Steyvers, M. (2004). “Finding scientific topics”. _Proceedings of the National Academy of Sciences_, 101, 5228–5235).

### Optimize Topics Interval

In general, including `--optimize-interval` leads to better identification of topics.

### hlda Parameter

The hlda parameter may help you identify the “best” number of topics in your corpus.


## Topic modeling and corpus size

### How many documents?

Topic modeling compares how words co-occur across documents, so it needs more than one document, and its results are more reliable with many documents of a decent size. What counts is the amount of text and how it is divided, not the number of files.

And **how large is large**? What would be considered the **least number of documents** (corpus size) for LDA/SLDA topic model?

**Is a corpus of 200 documents large enough? Is 20 words a good-size document?**

**There are no magic numbers.** The general rule of thumb is the more the better. Individual documents should also be of a decent size. Some researchers split documents into smaller units for analysis with interesting results.

Comparisons of documents in the hundreds and in the thousands yield significantly different results. Results based on thousands of documents are more reliable when evaluated by humans. In case of comparing different models (through topic coherence) it tells them apart to a good degree, whereas they tend to converge when the documents are in hundreds.

A good source of information for Gensim topic modeling is Micah Saxton’s “[Topic Modeling Best Practices](https://msaxton.github.io/topic-model-best-practices/)”.

### Take-away lessons

- The **number of documents** is the most important variable; a few (e.g., tens of) documents won’t work even if they are long; a few hundred documents should suffice but performance stabilizes after a large number of documents (1,000 documents for 100 topics). The figures quoted here are rules of thumb from one study, not thresholds the method imposes: a file is not a fixed quantity of text, and what counts is how much text there is and how it is divided.

  - **Split large documents** into subdocuments if you have large but few documents

  - **Sample** a fraction of documents if you have too many documents

- **Document length** plays a useful role too; short documents (e.g., less than 10 words) won’t work even if there are many of them; performance stabilizes after some large number of words per document (100 words for 100 topics)

### How to tell whether YOUR topics are trustworthy

No document count can tell you this, and a corpus that clears every rule of thumb can still produce topics that do not hold. Two checks answer it directly, and both take minutes.

**Run it twice.** LDA starts from a random initialisation, so fit the model a second time and compare. If the same topics come back, with the same words grouped the same way, they are a property of your corpus. If they move about, they are a property of that particular run, and no amount of interpretation will fix that. This is the single most useful check, and the one most often skipped.

**Vary the number of topics.** The NLP Suite’s default of 20 is a starting point, not a finding. Fit for several values and see which topics survive: the ones that persist across settings are the solid ones. Topic coherence scores can guide the choice, but read the topics themselves: a coherent-looking score over word lists nobody can name is not a result.

If the topics are unstable, the usual remedy is more documents rather than more text: split long documents into chapters or sections so each becomes a document. This gives the model more separate contexts to compare, which is what per-document topic proportions are estimated from. The NLP Suite's File Splitter does it.

And treat topics as evidence to be read, not as output to be reported. A topic is a list of words that co-occur; what it MEANS is your reading of it, and that reading is part of the analysis rather than something the model supplies.

## Topic Modeling: Gensim

### What is Gensim

Gensim is a Python-based topic-modeling LDA (Latent Dirichlet Allocation) algorithm ([this Gensim tutorial](https://www.machinelearningplus.com/nlp/topic-modeling-gensim-python/)). It is designed to automatically identify high quality semantic topics from a large number of documents.

### How to interpret the Gensim output

Gensim will display dynamic and interactive topic results as an html file using pyLDAvis.

An example of Gensim output looks like the following, using the five sample newspaper articles and 5 topics:

![](media/TIPS_NLP_Topic_modeling/03-ldavis.png)

### Intertopic distance map

The **left panel** is a two-dimensional projection by implementing multidimensional scaling. Each circle on the left represents a topic and is sorted in the decreasing order of prevalence. Circles that are nearer are more similar to each other. Meanwhile, the larger the circle is, the more prevalent the topic is among the input files. In general, **we would desire an output with nonoverlapping and big bubbles scattered throughout the chart, instead of small bubbles clustering together.**

On the **right panel**, the horizontal bar charts represent individual terms that can best represent the currently selected topic on the left. Selecting a topic on the left shows its most relevant terms on the right; hovering over a term on the right reveals the conditional distribution over topics for that term. The **blue bars** represent the “overall term frequency” in the entire corpus, while the **red bars** represent the “estimated term frequency within the selected topic.”

Topic 1 selected (λ = 1):

![](media/TIPS_NLP_Topic_modeling/03-ldavis_topic1.png)

### Relevance metric, λ value

By adjusting the value of λ, we can adjust the relevance metric, which is calculated by relevance (term w | topic t) = λ × log p(w | t) + (1 − λ) × log(p(w | t)/p(w)).  (Sievert and Shirley 2014)

Change the value of λ to adjust the term rankings – small values of **λ (near 0)** highlight potentially **rare, but exclusive terms for the selected topic**, and large values of **λ (near 1)** highlight **frequent, but not necessarily exclusive, terms for the selected topic**.

The same topic with λ = 0.2: common words such as _go_, _new_ and _know_ drop out, and words particular to the topic (_finder_, _waiter_, _restaurant_) move up.

![](media/TIPS_NLP_Topic_modeling/03-ldavis_topic1_lambda02.png)

“Setting λ = 1 results in the familiar ranking of terms in decreasing order of their topic-specific probability, and setting λ = 0 ranks terms solely by their lift,” where the lift is the ratio of reds to grays/blues; **high reds, high lift**.

### Coherence value (and number of topics)

How should you select the appropriate number of topics (k) to run your model? One way to finding the optimal number of topics is to build several LDA models using different values of number of topics and pick the one that gives the **highest coherence value**.

Choosing a ‘k’ that marks the end of a rapid growth of topic coherence usually offers meaningful and interpretable topics. Picking an even higher value can sometimes provide more granular subtopics. If we end up with the majority of our original texts all in a very limited number of topics, then we take that as a signal that we need to increase the number of topics; the settings were too coarse. (For more see Griffiths and Steyvers 2004).

**If you see the same keywords being repeated in multiple topics, it’s probably a sign that the ‘k’ is too large.**

### References

- Blei, David M., Andrew Y. Ng, and Michael I. Jordan. 2002. “Latent Dirichlet Allocation.” Advances in Neural Information Processing Systems, 14.

- Griffiths, T. L. and M. Steyvers. 2004. “Finding scientific topics”. Proceedings of the National Academy of Sciences, 101, 5228-5235.

- Sievert, Carson, and Kenneth Shirley. 2014. “LDAvis: A Method for Visualizing and Interpreting Topics.” Pp. 63–70 in Proceedings of the Workshop on Interactive Language Learning, Visualization, and Interfaces. Baltimore, Maryland, USA: Association for Computational Linguistics.

See also [Topic modeling with MALLET](<TIPS_NLP_Topic modeling.pdf>).

## Topic Modeling: MALLET

### What is MALLET

MALLET is a Java-based topic-modeling LDA (Latent Dirichlet Allocation) algorithm that aims to provide a simple way to analyze large volumes of unlabeled text ([MALLET's topic modeling page](http://mallet.cs.umass.edu/topics.php)). Different from other topic modeling tools like Gensim, MALLET uses an implementation of Gibbs sampling, a statistical technique meant to quickly construct a sample distribution, to create its topic models.

### Number of Topics

How do you know the number of topics to use? Is there a natural number of topics? What we have found is that one has to run the train-topics with varying numbers of topics to see how the composition file breaks down. If we end up with the majority of our original texts all in a very limited number of topics, then we take that as a signal that we need to increase the number of topics; the settings were too coarse. (For more see Griffiths and Steyvers 2004).

### What MALLET Output Looks Like

**It is important to note that MALLET includes an element of randomness, so the keyword lists will look different every time the program is run, even if on the same dataset.**

### Keys File (NLP-MALLET_Output_Keys.csv) and its chart

With the five sample newspaper articles and 5 topics, this is what the keys file looks like (the first 12 keywords of each topic):

| Topic # | Weight | Keywords |
|---|---|---|
| 0 | 0.00361 | chef tess it's danler back york book restaurant kitchen young waiters written … |
| 1 | 0.00345 | forest barkskins proulx duke duquet forests good micmac sel trees wife line … |
| 2 | 0.00328 | rowling robin strike career evil it's book robin's galbraith harry cedric death … |
| 3 | 0.00489 | rick finder money career father's fixer number relieved found author suspicion finder's … |
| 4 | 0.00329 | family abby denny red house tyler children son place it's he's i'm … |

- Column 1: contains the topic number, as many as specified in the parameter “Number of Topics” (topic 0, 1, 2, …);

- Column 2: gives an indication of the weight of that topic across all the documents analyzed; it is the Dirichlet parameter for the topic;

- Column 3: the key words that belong to each topic, one topic per line.

The NLP Suite also draws a bar chart of the topic weights (Excel or Plotly, as selected in the GUI).

![](media/TIPS_NLP_Topic_modeling/04-topic_weights.png)

### Composition File (NLP-MALLET_Output_Composition.csv)

The composition file has as many lines as documents imported (one document per line): column 1, Document ID; column 2, Document (name and directory path); then one column per topic (Topic #0 Weight in Document, Topic #1 Weight in Document, …), each giving the proportion of words in the document attributed to that topic (the topic number corresponds to column 1 of the keys file).

| Document ID | Document | Topic #0 | Topic #1 | Topic #2 | Topic #3 | Topic #4 |
|---|---|---|---|---|---|---|
| 0 | A Spool of Blue Thread.txt | 0.001% | 0.001% | 0.001% | 0.001% | 99.997% |
| 1 | Sweetbitter.txt | 99.998% | 0.001% | 0.001% | 0.001% | 0.001% |
| 2 | The Fixer.txt | 0.001% | 0.001% | 0.001% | 99.995% | 0.001% |
| 3 | Career of Evil.txt | 0.001% | 0.001% | 99.997% | 0.001% | 0.001% |
| 4 | Barkskins.txt | 0.001% | 99.997% | 0.001% | 0.001% | 0.001% |

With five reviews and five topics, each review takes almost all of its words from one topic of its own: _A Spool of Blue Thread_ (document # 0) from topic 4 (family abby denny red …); _Sweetbitter_ (document # 1) from topic 0 (chef tess it's danler …); _The Fixer_ (document # 2) from topic 3 (rick finder money career …); _Career of Evil_ (document # 3) from topic 2 (rowling robin strike career …); _Barkskins_ (document # 4) from topic 1 (forest barkskins proulx duke …). On a corpus this small, LDA mostly rediscovers the documents; on a larger corpus, documents share topics in varying proportions, and the composition file shows which documents a topic connects.

### Gensim vs. MALLET

The Python package Gensim has an LDA topic modeling implementation available in the NLP Suite. Gensim has excellent visualization of topics. The MALLET LDA algorithm, however, typically gives a better quality of topics; MALLET is also faster. MALLET has no visualization options of its own; the NLP Suite charts the topic weights, draws a heatmap of the topics by document, and shows the MALLET topics in the same pyLDAvis view as Gensim (NLP-MALLET_topics_pyLDAvis.html).

### References

- Blei, David M., Andrew Y. Ng, and Michael I. Jordan. 2002. “Latent Dirichlet Allocation.” _Advances in Neural Information Processing Systems_, 14.

- Griffiths, T. L. and M. Steyvers. 2004. “Finding scientific topics”. _Proceedings of the National Academy of Science_, 101, 5228-5235.

- Sievert, Carson and Kenneth Shirley. 2014. “LDAvis: A Method for Visualizing and Interpreting Topics.” Pp. 63–70 in Proceedings of the Workshop on Interactive Language Learning, Visualization, and Interfaces. Baltimore, Maryland, USA: Association for Computational Linguistics.

See also [Topic modeling with Gensim](<TIPS_NLP_Topic modeling.pdf>).
