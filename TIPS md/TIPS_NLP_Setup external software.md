---
title: "Optional software: installing and setting it up"
---

## Setup External Software Options

Some tools in the NLP Suite rely on external software packages: [Stanford CoreNLP](https://stanfordnlp.github.io/CoreNLP/), a parser and annotator (optional, since Stanza and spaCy come with the NLP Suite, but needed for a few options such as the CoreNLP gender annotator, quote extraction and normalized dates); [Gephi](https://gephi.org), for network graphs; Google Earth Pro, for maps; [WordNet](https://wordnet.princeton.edu/), a lexical database for the English language; and Java (JDK), which CoreNLP and Gephi need. The downloaded NLP Suite brings its own Java, so Java is listed only when you run the NLP Suite from source code. [MALLET](https://mimno.github.io/Mallet/), for topic modeling, is not set up here: it comes with the NLP Suite (since 1.6.57).

When using these tools, the NLP Suite needs to know where to find them on your computer. In the NLP Suite menu, the Setup panel’s ‘External software’ row has a ‘Set up’ button that opens the setup GUI where you save these locations.

![](media/TIPS_NLP_Setup_external_software/01-0001-06.png)

Select the software from the **Software DOWNLOAD from web** dropdown to open its download page, or from the **Software INSTALL on your machine** dropdown to point the NLP Suite to the folder where you installed it. The locations are saved in NLP_setup_external_software_config.csv when you close the GUI.

Thus, suppose you have downloaded WordNet. You now need to select the directory where you installed it.

![](media/TIPS_NLP_Setup_external_software/01-0002-00.png)

If, after installation, you move the WordNet directory, the NLP Suite will give you the following warning, asking you to reselect the WordNet directory (or any of the external software for that matter).

![](media/TIPS_NLP_Setup_external_software/01-0002-02.png)

(The config file is now called NLP_setup_external_software_config.csv.)

## Potential problems unzipping zip files in Windows

Suppose that you have downloaded the Stanford CoreNLP package in Windows system. Unless you are careful, when unzipping the archive,

![](media/TIPS_NLP_Setup_external_software/01-0002-05.png)

you may end up with a folder inside a folder: stanford-corenlp-4.2.2/stanford-corenlp-4.2.2.

![](media/TIPS_NLP_Setup_external_software/01-0002-07.png)

![](media/TIPS_NLP_Setup_external_software/01-0002-08.png)

The software installation algorithm, however, checks that the appropriate files are under the top directory.

![](media/TIPS_NLP_Setup_external_software/01-0003-00.png)

Make sure you do not end up with the same folder name twice, one inside the other.

## Installing Stanford CoreNLP

The NLP Suite can use the freeware **Stanford CoreNLP** package for several of its NLP tasks (among others, parser, coreference, sentiment analysis), and some annotators (gender of nouns and pronouns, dialogue/quotes, normalized dates) run only with it. Stanza and spaCy, which need no download, can do most of the same tasks. To use CoreNLP, it needs to be downloaded and installed. Since CoreNLP is a Java program, it also needs **Java**: the NLP Suite downloaded as a zip (Windows or Mac) includes it, so the “Java download” section below is only for running the NLP Suite from source code.

## Stanford CoreNLP download

You can download the latest release of the Java CoreNLP at

[the CoreNLP download page](https://stanfordnlp.github.io/CoreNLP/download.html)

![](media/TIPS_NLP_Setup_external_software/02-0001-07.png)

The screenshots show version 4.1.0; download whatever release is current. Click the download link of the latest release. You will find a zip file in your Downloads folder; it takes several minutes to download, since it is very large.

### Stanford CoreNLP installation

Once download is complete, unzip CoreNLP.

![](media/TIPS_NLP_Setup_external_software/02-0002-02.png)

You can place the stanford-corenlp folder anywhere on your computer. Then tell the NLP Suite where it is: in the NLP Suite menu, in the Setup panel, click External software, choose Stanford CoreNLP in the Software INSTALL on your machine dropdown, and select the stanford-corenlp folder.

![](media/TIPS_NLP_Setup_external_software/02-0002-04.png)

**Warning.** On some machines, CoreNLP will not work unless the folder is placed inside the NLP Suite folder or even its src folder. This is very unusual.

