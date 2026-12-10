---
title: "About the NLP Suite package"
---

## NLP Suite

## Mission statement & target audience

In an age of **big** **data**, the purpose of the suite is rather to provide humanists and social scientists a wide range of **computational tools for the analysis and visualization of smaller datasets**, the more typical datasets humanists and social scientists use (e.g., the works of one Nobel Prize winner, a handful of in-depth interviews, a few thousand newspaper articles).

Furthermore, the NLP Suite is designed for non-specialists, for scholars with **no knowledge or little knowledge of Natural Language Processing**.

## GNU license agreement

The suite of Python NLP (Natural Language Processing) tools made available here have been developed by Roberto Franzosi and a team of collaborators at Emory University. The Suite is distributed freely under a **GNU License Agreement** ([GNU General Public License v3](https://www.gnu.org/licenses/gpl-3.0.en.html)).

## Introduction to the suite of NLP tools

**The Suite is expanding in functions and help files on a weekly basis.** The current release consists of

1. some 210 Python 3 files with several functions in each,

2. some 170 TIPS (help) files.

The TIPS complement, with far more extensive explanations, the online HELP, ReadMe, and reminder messages available for each script.

### Suite architecture

The Python scripts in the NLP Suite have filenames that clearly identify the Suite architecture. Filename suffixes designate two types of files: main and util. Each tool is a pair: X_main.py lays out its GUI and starts the run, and X_util.py does the work.

__main files: the GUIs_

_main files are the only ones that you can run in command line independently of others; they will call both GUI and util files.

The NLP Suite provides a set of user-friendly GUIs (Graphical User Interface) scripts to make complex tasks available to non-specialists. Each GUI comes with a set of ?HELP buttons that provide minimal help for a specific line in the GUI, a ReadMe button for overall help on the tools available for the GUI, a set of pdf TIPS files for detailed help, and reminders for the novice. Some 170 (and growing) TIPS files accompany the NLP Suite.

__util files_

The _util files do all the computational heavy lifting behind each _main script.

#### Filename suffixes and prefixes

All scripts suffixed by main can be run independently of NLP_menu_main.py. Thus on command line you can type, for instance, `python src/html_annotator_main.py` and it will open the annotator GUI without the menu. Filename prefixes cluster together scripts used for the same purpose. Thus annotator identifies all files dealing with html annotation.

## What the NLP GUI can do: An overview

When you start the NLP Suite (or type `python src/NLP_menu_main.py` in command line), this is what you see. A GUI (Graphical User Interface) that provides access to all tools available in the NLP Suite.

![](media/TIPS_NLP_NLP_Suite_Package_description/01-0004-08.png)

In the menu, click a category on the left (for example, Data & files) to list its tools, or type in the search box (e.g., topic, sentiment), then select a tool and click Open.

### TIPS files

And here is a sample of a TIPS file, opened directly from the NLP Suite.

![](media/TIPS_NLP_NLP_Suite_Package_description/01-tips_sample.png)

Some TIPS have more elaborate structures complete with Table of Contents.

![](media/TIPS_NLP_NLP_Suite_Package_description/01-tips_sample_toc.png)

### ? HELP and ReadMe messages

This is a typical help message for a ? HELP button.

![](media/TIPS_NLP_NLP_Suite_Package_description/01-0007-03.png)

### Reminder messages

And here is a typical reminder, the one you get the first time you run VADER sentiment analysis:

> **VADER Sentiment Analysis system requirements**
>
> VADER relies on the NLTK resource vader_lexicon, which the NLP Suite downloads automatically the first time you run VADER (you must be connected to the internet).
>
> If VADER fails to run, check your internet connection and run it again.

## Specialized GUIs

You can run the tools in the NLP Suite via the menu (NLP_menu_main.py), or you can also run each separately, for as long as it is a _main type file. One of the core tools is parsers_annotators_main (Parsers & annotators). It runs the parser selected in the setup (Stanford CoreNLP, Stanza or spaCy), and many other tools rely on its output, the CoNLL table.

[The Stanford CoreNLP](https://stanfordnlp.github.io/CoreNLP/) provides a wide range of open source, freeware natural language processing tools (originally in Java and more recently also in Python). The parser is at the core of their tools; it produces the CoNLL table used for many subsequent analyses.

## How to run the NLP Suite

There are two ways: the zip, which most users want, and the source code.

**From the zip.** Download the NLP Suite for your computer (Windows or Mac) from the release page on GitHub and unzip it. It includes Python with every library the tools use, and Java. Start it with `NLP_Suite.exe` on Windows, or `Launch NLP Suite (Mac).command` on a Mac. Of the external software (Stanford CoreNLP, MALLET, Gephi, Google Earth Pro), you install only what your tools need; skip the Python, Java and libraries sections below. The NLP Suite checks for new releases and updates itself.

**From source code.** Clone or download the GitHub repository, then install Python, Java and the Python libraries as described below, and start the NLP Suite from the command line with `python src/NLP_menu_main.py`. The rest of this section is mostly for this way.

### The NLP Suite folder

Wherever you unzip or clone it, your NLP Suite folder will look like this (the zip adds `python-env` and `jre`).

```
NLP-Suite/
    config/            your settings (created the first time you run the NLP Suite)
    lib/               word lists, dictionaries, sample data, images
    reminders/         the reminders and whether you asked to see them again
    src/               the Python code: one *_main.py per GUI, *_util.py for the work
    TIPS/              these help files, as pdf
    python-env/        Python and every library (zip only)
    jre/               Java, for Stanford CoreNLP and MALLET (zip only)
    requirements.txt   the Python libraries (for running from source)
```

The **config subdirectory** contains csv files with your settings, e.g., NLP_default_IO_config.csv (the default input and output options) and NLP_default_package_language_config.csv (the parser and corpus language chosen in the setup).

```
config/
    GIS_geocode_cache.json
    license_config.csv
    NLP_appearance_config.csv
    NLP_default_IO_config.csv
    NLP_default_package_language_config.csv
    NLP_setup_external_software_config.csv
    shape_of_stories_config.csv
```

The **lib subdirectory** will contain a set of files used by various scripts.

```
lib/
    concretenessLib/
    config_defaults/
    CoreNLP_enhanced_dependencies/
    iconicityLib/
    images/
    namesGender/
    sampleData/
    sentimentLib/
    wordLists/
    FrameNet_frames.csv
    VerbNet_classes.csv
    release_version.txt
    ...
```

The **TIPS subdirectory** contains some 170 pdf help files for the various NLP tools.

```
TIPS/
    TIPS_NLP_Acknowledgments External Programs.pdf
    TIPS_NLP_Running from source.pdf
    TIPS_NLP_Running from source.pdf
    TIPS_NLP_Annotator DBpedia.pdf
    ...
```

### Download and install Python and Java (from source code only)

From source code, to run the Python and Java NLP tools you will also need to install both Python and Java. Read the TIPS files

[Installing Python (Anaconda)](<TIPS_NLP_Running from source.pdf>)

[Installing Java](<TIPS_NLP_Running from source.pdf>)

### Install Python libraries (from source code only)

There is an important file inside your NLP directory: requirements.txt (on the function of a requirements.txt file, see [Installing Python (Anaconda)](<TIPS_NLP_Running from source.pdf>)). The file contains all the Python libraries used by the various scripts of the NLP Suite. Run it, to install automatically all the libraries once and for all.

```bash
pip install -r requirements.txt
pip install -r requirements-windows.txt   # on a Mac: requirements-mac.txt
```

### Download and install Stanford CoreNLP: A language parser and more

Depending upon which tools you use you will also need to install various other **freeware** tools. One such fundamental tool is the suite of NLP tools by [Stanford CoreNLP](https://stanfordnlp.github.io/CoreNLP/download.html). Read the TIPS file

[Installing Stanford CoreNLP](<TIPS_NLP_Setup external software.pdf>)

### Download and install Gephi: A network software

You will also want to download and install Gephi, a freeware network software ([gephi.org](https://gephi.org/users/download/)).

### Download and install Google Earth Pro: A Geographic Information System (GIS) software

The NLP Suite draws maps with Python folium by default, which needs nothing installed. If you want maps in Google Earth Pro, a freeware Geographic Information System (GIS) software, download and install it ([Google Earth](https://www.google.com/earth/versions/)).

### Run the NLP Suite from source code

Open a terminal (Mac) or the Anaconda Prompt (Windows), change directory to your NLP Suite folder and type

```bash
python src/NLP_menu_main.py
```

hit return and the NLP Suite menu opens:

![](media/TIPS_NLP_NLP_Suite_Package_description/01-0028-06.png)

This GUI (Graphical User Interface) will give you access to all NLP tools available in the NLP Suite (see all sections below). You can run any of the scripts that have an embedded GUI directly, without accessing first the NLP GUI. Just type, for instance,

```bash
python src/parsers_annotators_main.py
```

Or

```bash
python src/GIS_main.py
```

and their GUIs will open up.

## NLP Suite General Tools

### The NLP Suite main GUI (Graphical User Interface)

When you start the NLP Suite (NLP_Suite.exe on Windows, “Launch NLP Suite (Mac).command” on a Mac, or `python src/NLP_menu_main.py` from source code), the main NLP Suite GUI opens.

![](media/TIPS_NLP_NLP_Suite_Package_description/02-0001-05.png)

As the GUI makes clear, the NLP Suite provides two sets of tools: General utility tools and tools for linguistic analysis of texts via Natural Language Processing (NLP). This TIPS file provides a brief introduction to the General utility tools. Read [Tools of linguistic analysis](<TIPS_NLP_NLP Suite Package description.pdf>).

In the menu, pick a category on the left (or type in the search box), select a tool, and click Open to open its more specialized GUI. The menu is only a front end to all the things you can do with the NLP Suite.

### General utility tools

The GENERAL UTILITY group of categories brings together a number of tools for dealing with data and files, very basic statistical analyses, and data visualization.

### Data & files

The scripts provide multiple ways of dealing with data and files. The **Data manipulation** tools, for instance, allow you to merge, concatenate, append, and extract fields from csv files. The **File-type converter** converts csv, docx, pdf and rtf files to txt format. **txt format is the only file-type format NLP tools accept.** There are several tools that deal with **file content** (merging or splitting files, for instance) and **file names** (checking for the well-formedness of filenames that embed metadata information). Among the file checker tools, the **File checker (file content utf-8 encoding)** is of special importance since most NLP algorithms expect in input txt files that are utf-8 encoded.

![](media/TIPS_NLP_NLP_Suite_Package_description/02-0002-02.png)

### Pre-processing

Once again, among the file checker tools, the **File checker (file content utf-8 encoding)** is of special importance since most NLP algorithms expect in input txt files that are utf-8 encoded. Other tools in the Pre-processing list offer specialized options, like checking the **Similarities between words (Levenshtein distance)** in a document or **Similarities between documents (via TF-IDF)** in all the documents in your corpus, or the **Spelling checkers**.

![](media/TIPS_NLP_NLP_Suite_Package_description/02-0002-05.png)

### Statistics

The NLP Suite is not designed for statistical analyses. It provides very basic statistical tools either for numeric data in a csv file or basic statistics for your corpus (e.g., number of documents, sentences, words, n-grams computation). For more sophisticated analyses, please use R, or any other statistical package you are familiar with (e.g., SPSS or STATA) on any of the csv files generated as output by the various NLP scripts.

![](media/TIPS_NLP_NLP_Suite_Package_description/02-0003-00.png)

### Visualization

The NLP Suite provides a variety of data visualization tools, from Excel charts, to maps in Google Earth Pro, network graphs in Gephi, word clouds in a variety of software options. Of special interest are the annotators that produce annotated html files from input txt files either via user dictionaries, knowledge-base systems such as DBpedia or YAGO, or the special gender annotator that annotates a document for male/female proper names and pronouns. **It should be noted that nearly all scripts produce in output not just csv files of results but also Excel charts based on those results.**

![](media/TIPS_NLP_NLP_Suite_Package_description/02-0003-03.png)

## NLP Suite Tools of Linguistic Analysis

### Tools of linguistic analysis

The label groups together a number of tools for dealing with the automatic computational analysis of texts, an approach better known as Natural Language Processing (NLP). The tools, listed under LINGUISTIC ANALYSIS in the menu, are divided into three categories (Corpus, Corpus / document, Sentence) depending upon what they require in input: a corpus of multiple documents, a corpus or a single file. And whatever the input (corpus or single document) the Sentence Analysis Tools allow you to zoom into a more fine-grained analysis of texts at the sentence level.

### Corpus

The tools in this group can **only** be applied to a set of documents in input. They cannot be applied to a single document. Topic modeling with MALLET requires a further download and installation of the freeware MALLET.

![](media/TIPS_NLP_NLP_Suite_Package_description/03-0002-03.png)

### Corpus / document

The tools under this label are the largest set of NLP tools in the Suite. At the heart of the group are the parsers and annotators (**Stanford CoreNLP**, **spaCy** and **Stanza**, chosen in Setup; CoreNLP also brings the coreference, gender, date and quote annotators). The parser produces in output the CoNLL table which is the basis of a large number of analytical tools in the NLP Suite (e.g., clausal analysis, noun and verb analysis). You will also find here such tools as Sentiment or Concreteness analysis or the SVO (Subject-Verb-Object) extractor.

![](media/TIPS_NLP_NLP_Suite_Package_description/03-0002-06.png)

### Sentence

This category holds one entry, Sentence analysis (all options), which opens a GUI gathering the tools that allow you to go deeper into the analysis of texts. Instead of broad, sweeping views of your corpus afforded by Topic modeling tools or the Co-Occurrences VIEWER, the sentence-level tools act more like a microscope rather than a telescope. By visualizing the behavior of various textual indicators by sentence index, the tools give you a way to explore the tempo of writing.

![](media/TIPS_NLP_NLP_Suite_Package_description/03-0003-02.png)
