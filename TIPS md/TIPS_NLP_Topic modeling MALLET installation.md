---
title: "Installing MALLET"
---

# Topic Modeling: MALLET Installation

**The downloaded NLP Suite (the zip for Windows or Mac) comes with MALLET 2.1.1 and the Java it needs, in its `mallet` and `jre` folders, so there is nothing to install:** select MALLET in Topic modeling and click Run. Any folder works, with or without blanks (spaces) in its path, for the NLP Suite, your corpus and your output: since 1.6.57 the NLP Suite runs MALLET through Java directly rather than through MALLET's own `mallet` and `mallet.bat` scripts, which broke on blanks.

## Another MALLET, or the NLP Suite from source code

A MALLET folder chosen in Setup external software comes before the one in the download. Download MALLET from [MALLET's releases on GitHub](https://github.com/mimno/Mallet/releases): the file `mallet-2.1.1-bin.zip` (the same zip for Windows and Mac). Unpack it and select the unpacked folder (it contains `bin` and `lib`) in Setup external software. You do not need to set the MALLET_HOME environment variable.

MALLET 2.1 needs Java's `jdk.jshell` module. The Java that comes with the NLP Suite has it since 1.6.57. Running from source code with Java installed separately as a runtime (JRE) rather than a Java Development Kit (JDK), MALLET 2.1 would stop with "NoClassDefFoundError: jdk/jshell/JShellException", so the NLP Suite says so before it starts; install a JDK (for example [Temurin 17](https://adoptium.net/)). MALLET 2.0.8, from [the old MALLET download page](http://mallet.cs.umass.edu/download.php) (its folder contains `bin` and `class`), still works on a JRE and gives the same topics.

## References

Blei, David M., Andrew Y. Ng, and Michael I. Jordan. 2002. “Latent Dirichlet Allocation.” _Advances in Neural Information Processing Systems_ 14.

Griffiths, T. L. and M. Steyvers. 2004. “Finding scientific topics”. _Proceedings of the National Academy of Sciences_, 101, 5228–5235.

Sievert, Carson and Kenneth Shirley. 2014. “LDAvis: A Method for Visualizing and Interpreting Topics.” Pp. 63–70 in Proceedings of the Workshop on Interactive Language Learning, Visualization, and Interfaces. Baltimore, Maryland, USA: Association for Computational Linguistics.

## Further readings: More TIPS files

- [Topic modeling with MALLET](<TIPS_NLP_Topic modeling MALLET.pdf>)
- [Topic modeling with Gensim](<TIPS_NLP_Topic modeling Gensim.pdf>)
- [Installing Java](<TIPS_NLP_Java download install run.pdf>)
