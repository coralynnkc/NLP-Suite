---
title: "Running from source: Python, Java and the NLP environment"
---

**If you downloaded the NLP Suite zip (Windows or Mac), skip this page.** The zip brings its own Python with every package the NLP Suite uses (the `python-env` folder) and its own Java 17 (the `jre` folder). This page is for running the NLP Suite from source code.

## Python and the NLP environment

The NLP Suite is built and tested on Python 3.13. The easiest way to get it is Anaconda, from [anaconda.com](https://www.anaconda.com/download): it installs Python together with conda, which keeps each project's packages in its own *environment*. On Windows, work in the **Anaconda Prompt** (in the Start menu), not the regular command prompt; on a Mac, in the Terminal.

Create an environment called NLP and switch to it (give the `python=3.13` flag: without it, the new environment has no pip):

```bash
conda create -n NLP python=3.13 -y
conda activate NLP
```

Then, from the main NLP Suite folder, install every package at once, not one by one (one at a time can lead to version conflicts). The requirements files pin the versions the NLP Suite is tested with:

```bash
pip install -r requirements.txt
pip install -r requirements-windows.txt    # on a Mac: requirements-mac.txt
python -m spacy download en_core_web_sm
```

You do not need to download NLTK data yourself: the NLP Suite downloads what it needs the first time a tool uses it.

## Java

Stanford CoreNLP and MALLET are written in Java, so you need Java 17, the version the zip ships with. Get it free from [Eclipse Temurin](https://adoptium.net/temurin/releases/?version=17):

- **Windows:** choose **Windows**, **x64** and the **.msi** installer, then double-click the downloaded file and follow the installer.
- **Mac:** choose **macOS** and your processor, **aarch64** for Apple silicon (M1 and later) or **x64** for Intel, and the **.pkg** installer; double-click it in your Downloads folder and follow the installer.

To check, open a new terminal and type `java -version`. The first line should name version 17 (for example, `openjdk version "17.0.13"`). If the command is not found, open a new terminal and try again; on Windows, restart the computer if it is still not found.

## Run the NLP Suite

```bash
conda activate NLP
cd <your NLP Suite folder>
python src/NLP_menu_main.py
```

or `python src/<tool>_main.py` to open one tool directly. The first command opens the NLP Suite menu:

![](media/TIPS_NLP_Running_from_source/01-0007-00.png)

If `python` is not recognized in the environment, try `py` instead.

## Useful conda and pip commands

Every pip command acts on the environment you are in: the prompt starts with its name, `(NLP)` or `(base)`.

| Command | What it does |
|---|---|
| `conda activate NLP` | Switch to the NLP environment |
| `conda deactivate` | Leave it |
| `conda env list` | List your environments (at least *base* and *NLP*) |
| `conda list` | List the packages in the environment you are in |
| `conda env remove --name NLP` | Delete an environment (leave it first with `conda deactivate`); create it again as above |
| `pip install pandas` | Install a package |
| `pip install pandas==2.2.3` | Install a specific version |
| `pip uninstall pandas` | Uninstall a package |
| `pip show pandas` | Show the installed version |
| `pip install pdfminer.six --user` | Install for your user only, if pip gives a permission error |

When the NLP Suite tells you a package is missing (a new tool may need one that was not in `requirements.txt` when you installed), install it in the NLP environment with `pip install` and the package name.

To let someone reproduce your environment, export it with `conda env export > environment.yml` (in the NLP environment); they create theirs with `conda env create -f environment.yml`. See also the [conda guide to environments](https://conda.io/projects/conda/en/latest/user-guide/tasks/manage-environments.html).

## pip says the package is installed, but the NLP Suite says it is not

Packages are installed in one environment at a time, and the NLP Suite runs in the NLP environment. A new terminal usually opens in *base*, and a package installed there is invisible to the NLP Suite. Switch first, then install:

```bash
conda activate NLP
pip install pandas
```

**Mac:** since macOS 10.15 (Catalina) the default shell is zsh. If packages (e.g., spaCy) still fail to install, you may be running the older bash shell: switch with `chsh -s /bin/zsh`, or stay with bash and run `conda init bash`, then install the packages again.

