"""
TWO STEPS ARE INVOLVED
STEP ONE: IMPORT YOUR CORPUS
    COMMAND: bin\\mallet import-dir --input folder\\files --output tutorial.mallet --keep-sequence --remove-stopwords

    Here, we tell MALLET to import all the TXT files of your corpus and to create a single MALLET-formatted file in output
    Parameter: --keep-sequence keep the original texts in the order in which they were listed;
    Parameter: --remove-stopwords strip out the stop words (words such as and, the, but, and if that occur in such frequencies that they obstruct analysis) using the default English stop-words dictionary.
    INPUT: all TXT files of your corpus
    OUTPUT: (tutorial.mallet) a single MALLET-formatted file containing all TXT input files

STEP TWO
    COMMAND: bin\\mallet train-topics  --input tutorial.mallet --num-topics 20 --output-state topic-state.gz --output-topic-keys tutorial_keys.txt --output-doc-topics tutorial_compostion.txt
    Here, we tell MALLET to create a topic model (train-topics) and everything with a double hyphen afterwards sets different parameters

    This Command trains MALLET to find 20 topics
       INPUT: the output file from STEP ONE (your tutorial.mallet file)
       OUTPUT (.gz): a .gz compressed file containing every word in your corpus of materials and the topic it belongs to (.gz; see www.gzip.org on how to unzip this)
       OUTPUT (KEYS): a CSV or TXT document (tutorial_keys.txt) showing you what the top key words are for each topic
       OUTPUT (COMPOSITION): a CSV or TXT  file (tutorial_composition.txt) indicating the breakdown, by percentage, of each topic within each original text file you imported.
           To see the full range of possible parameters that you may want to tweak, type bin\\mallet train-topics ?help at the prompt

All OUTPUT file names can be changed and MALLET will still run successfully
 OUTPUT file names extensions for step two can be TXT or CSV
"""

import sys

import GUI_util
import IO_libraries_util

if not IO_libraries_util.install_all_Python_packages(
    GUI_util.window, "MALLET Topic modeling", ["os", "tkinter.messagebox", "subprocess"]
):
    sys.exit(0)

import os
import subprocess
import tkinter.messagebox as mb

import charts_util
import csv_words_util
import file_converter_util
import IO_files_util
import IO_user_interface_util
from topic_modeling_corpus_size_util import corpus_size_advice

# iterations between hyperparameter optimizations: MALLET's documentation and the Programming Historian
# lesson cited below both use a fixed small number. The GUI used to pass the NUMBER OF TOPICS here.
OPTIMIZE_INTERVAL = 20
# MALLET's Gibbs sampler is seeded from the clock unless --random-seed is given (0 also means the clock):
#   with a fixed seed the same corpus gives the same topics on every RUN
RANDOM_SEED = 1


# the Java classes behind bin/mallet's two commands that topic modeling uses
MALLET_CLASSES = {
    "import-dir": "cc.mallet.classify.tui.Text2Vectors",
    "train-topics": "cc.mallet.topics.tui.TopicTrainer",
}


def mallet_classpath(MALLETDir, version):
    """MALLET's jars, as bin/mallet puts them on the class path: lib/* (2.1), or class + lib/mallet-deps.jar
    (2.0.8). Java expands the * itself."""
    if version == "2.1":
        return os.path.join(MALLETDir, "lib", "*")
    return os.path.join(MALLETDir, "class") + os.pathsep + os.path.join(MALLETDir, "lib", "mallet-deps.jar")


def java_command(java_executable, MALLETDir, version, memory="1g"):
    """The start of a MALLET command line: Java with bin/mallet's options and class path.

    MALLET is run through Java directly, not through bin/mallet or mallet.bat (1.6.57). Those scripts broke on
    any path with a space (bin/mallet does not quote its own folder; mallet.bat splits its arguments on spaces),
    needed MALLET_HOME on Windows and an executable bit on the Mac, and ran whatever `java` came first on the PATH.
    An argument list needs none of that, so the MALLET folder, the corpus and the output may contain spaces."""
    return [
        java_executable,
        "-Xmx" + memory,
        "-ea",
        "-Djava.awt.headless=true",
        "-Dfile.encoding=UTF-8",
        "-classpath",
        mallet_classpath(MALLETDir, version),
    ]


def mallet_commands(java_cmd, inputDir, formatted_file, num_topics, optimize, state_file, keys_file, composition_file):
    """The two MALLET command lines, import-dir and train-topics, as argument lists (java_cmd: java_command())."""
    import_cmd = java_cmd + [
        MALLET_CLASSES["import-dir"],
        "--input",
        inputDir,
        "--output",
        formatted_file,
        "--keep-sequence",
        "--remove-stopwords",
    ]
    train_cmd = java_cmd + [MALLET_CLASSES["train-topics"], "--input", formatted_file, "--num-topics", str(num_topics)]
    if optimize:
        train_cmd += ["--optimize-interval", str(OPTIMIZE_INTERVAL)]
    train_cmd += [
        "--random-seed",
        str(RANDOM_SEED),
        "--output-state",
        state_file,
        "--output-topic-keys",
        keys_file,
        "--output-doc-topics",
        composition_file,
    ]
    return import_cmd, train_cmd


MALLET_RELEASE = "2.1.1"
MALLET_URL = "https://github.com/mimno/Mallet/releases/download/v2.1.1/mallet-2.1.1-bin.zip"
MALLET_SHA256 = "f8a8c6be364d2cceda91534fef0045442fec920741c6fb256d68bb15f983910a"  # as in build-installers.yml


def install_MALLET(root, url=MALLET_URL, sha256=MALLET_SHA256):
    """Download MALLET into <root>/mallet and return that folder; raises OSError or ValueError on failure.

    The downloaded NLP Suite brings MALLET (build-installers.yml); a source checkout gets the same release here
    on its first MALLET run, so MALLET is never set up by hand (it left Setup external software in 1.6.57)."""
    import hashlib
    import shutil
    import tempfile
    import urllib.request
    import zipfile

    target = os.path.join(root, "mallet")
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        archive = os.path.join(tmp, "mallet.zip")
        with urllib.request.urlopen(url, timeout=60) as r, open(archive, "wb") as f:
            shutil.copyfileobj(r, f)
        with open(archive, "rb") as f:
            got = hashlib.sha256(f.read()).hexdigest()
        if got != sha256:
            raise ValueError(f"the MALLET download has SHA-256 {got}, expected {sha256}")
        with zipfile.ZipFile(archive) as z:
            z.extractall(tmp)
        unpacked = os.path.join(tmp, "mallet-" + MALLET_RELEASE)
        shutil.rmtree(os.path.join(unpacked, "sample-data"), ignore_errors=True)
        shutil.rmtree(target, ignore_errors=True)
        shutil.move(unpacked, target)
    return target


def ensure_MALLET():
    """The MALLET folder to run (the one in the download, else one downloaded now), or None after an error."""
    MALLETDir = IO_libraries_util.bundled_MALLET_dir()
    if MALLETDir:
        return MALLETDir
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    print(f"Downloading MALLET {MALLET_RELEASE} (3 MB) into {root}{os.sep}mallet, once")  # noqa: T201
    try:
        return install_MALLET(root)
    except (OSError, ValueError) as e:
        mb.showerror(
            title="MALLET could not be downloaded",
            message=f"The NLP Suite downloads MALLET {MALLET_RELEASE} the first time you run it from source code, "
            f"and the download failed:\n\n{e}\n\nCheck your internet connection and try again.",
        )
        return None


def java_has_jshell(list_modules_output):
    """True if `java --list-modules` printed jdk.jshell, the module MALLET 2.1 needs (each line "name@version")."""
    return any(line.strip().split("@")[0] == "jdk.jshell" for line in list_modules_output.splitlines())


def jshell_missing(MALLETDir, java_executable):
    """True when the folder is MALLET 2.1 and the Java it will run on has no jdk.jshell, so every MALLET command
    would stop with NoClassDefFoundError: jdk/jshell/JShellException. The download's Java has it since 1.6.57;
    a Java runtime (JRE) installed separately, for a run from source, does not. False when it cannot tell."""
    try:
        if IO_libraries_util.MALLET_version_of_folder(os.listdir(MALLETDir)) != "2.1":
            return False
        out = subprocess.run([java_executable, "--list-modules"], capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.SubprocessError):
        return False
    return out.returncode == 0 and not java_has_jshell(out.stdout)


def mallet_outputs_missing(keys_file, composition_file):
    """The expected MALLET outputs that do not exist. EITHER missing means MALLET failed (the check used
    to fire only when BOTH were missing)."""
    return [f for f in (keys_file, composition_file) if not os.path.isfile(f)]


# RUN section __________________________________________________________________________________________________________


def run_MALLET(inputDir, outputDir, openOutputFiles, chartPackage, dataTransformation, OptimizeInterval, numTopics):
    MALLETDir = ensure_MALLET()
    if MALLETDir is None:
        return
    print("MALLET: " + MALLETDir)  # noqa: T201

    java_executable = IO_libraries_util.get_java_executable()
    if jshell_missing(MALLETDir, java_executable):
        mb.showerror(
            title="MALLET 2.1 needs a full Java",
            message="MALLET 2.1 needs Java's jdk.jshell module, which the Java this NLP Suite runs on does not have"
            " (a Java runtime, JRE, rather than a Java Development Kit, JDK).\n\nThe downloaded NLP Suite comes with"
            " a Java that has it. If you run the NLP Suite from source, install a JDK (for example Temurin 17).",
        )
        return
    java_cmd = java_command(
        java_executable, MALLETDir, IO_libraries_util.MALLET_version_of_folder(os.listdir(MALLETDir))
    )

    filesToOpen = []

    if not os.path.isdir(inputDir):
        mb.showerror(
            title="Input directory error",
            message="The selected input directory does NOT exist.\n\nPlease, select a different directory "
            "and try again.",
        )
        return
    if not os.path.isdir(outputDir):
        mb.showerror(
            title="Output directory error",
            message="The selected output directory does NOT exist.\n\nPlease, select a different directory "
            "and try again.",
        )
        return

    numFiles = IO_files_util.GetNumberOfDocumentsInDirectory(inputDir, "txt")
    # the same judgement as Gensim's (see topic_modeling_corpus_size_util): an error only with 0 or 1
    # documents, advice (not a default-No dialog) under 50
    level, advice = corpus_size_advice(numFiles)
    if level == "error":
        mb.showerror(title="Topic modeling: not enough documents", message=advice)
        return
    if level == "advice":
        mb.showinfo(title="Topic modeling: a note on corpus size", message=advice)

    """
    All OUTPUT file names can be changed and MALLET will still run successfully
    OUTPUT file names extensions for step two can be TXT or CSV
    """
    # output.mallet
    TXTFiles_MALLETFormatted_FileName = os.path.join(outputDir, "MALLETFormatted_TXTFiles.mallet")
    # output.csv or output.txt
    Composition_FileName = os.path.join(outputDir, "NLP-MALLET_Output_Composition")
    # keys.tsv or keys.txt
    Keys_FileName = os.path.join(outputDir, "NLP-MALLET_Output_Keys.tsv")
    # output.gz
    Compressed_FileName = os.path.join(outputDir, "NLP-MALLET_Output_Compressed.gz")

    # filesToOpen.append(Composition_FileName+'.csv')
    # filesToOpen.append(Keys_FileName+'.csv')
    #
    """
    The Key table has as many lines as desired topics and three columns 
        TOPIC #, 
        WEIGHT OF TOPIC that measures the weight of the topic across all the documents,
        KEY WORDS IN TOPIC that lists a set of typical words belonging to the topic.
        
    The Composition table has as many lines as documents analyzed (one document per line) and several columns:
        column 1 (Document ID), 
        column 2 (Document with path), 
        and as many successive pairs of columns as the number of topics, with column pairs as follow: 
            TOPIC is a number corresponding to the number in column 1 in the Keys file; 
            PROPORTION measures the % of words in the document attributed to that topic
            (pairs sorted in descending PROPORTION order).
    """

    # mb.showwarning(title="MALLET output files", message="The Python MALLET wrapper runs MALLET with default options. "
    #                                                     "If you want to provide custom options, please run MALLET "
    #                                                     "from the command prompt.\n\nThe NLP MALLET produces four "
    #                                                     "files in output (refer to the MALLET TIPS file for what each"
    #                                                     " file contains):\n\n" +
    #                                                     TXTFiles_MALLETFormatted_FileName + "\n" +
    #                                                     Composition_FileName + "\n" +
    #                                                     Keys_FileName + "\n" +
    #                                                     Compressed_FileName)

    startTime = IO_user_interface_util.timed_alert(
        GUI_util.window,
        2000,
        "Analysis start",
        "Started running MALLET Topic modeling at ",
        True,
        "Depending upon corpus size, computations may take a while... Please, be patient...",
    )

    import_cmd, train_cmd = mallet_commands(
        java_cmd,
        inputDir,
        TXTFiles_MALLETFormatted_FileName,
        numTopics,
        OptimizeInterval,
        Compressed_FileName,
        Keys_FileName,
        Composition_FileName,
    )

    # FIRST STEP
    # The output file MALLETFormatted_TXTFiles.mallet contains all corpus TXT files properly formatted for MALLET
    import_rc = subprocess.call(import_cmd)

    # SECOND STEP
    # The output file Composition_FileName is a tsv file indicating the breakdown, by percentage,
    # of each topic within each original imported text file
    # The output file Keys_FileName is a text file showing what the top key words are for each topic
    # the .gz file contains in .gz compressed form every word in your corpus, with each topic associated with each
    # see www.gzip.org on how to unzip this
    # Interval Optimization leads to better results according to
    # http://programminghistorian.org/lessons/topic-modeling-and-mallet
    train_rc = subprocess.call(train_cmd)

    IO_user_interface_util.timed_alert(
        GUI_util.window, 2000, "Analysis end", "Finished running MALLET Topic modeling at ", True, "", True, startTime
    )

    # https://stackoverflow.com/questions/29759305/how-do-i-convert-a-tsv-to-csv

    # convert to csv MALLET tsv output files
    # read MALLET tab-delimited files; both Keys_FileName and Composition_FileName must be converted

    # the files decide (a .bat exit code is not something to trust); the exit codes only name the step
    if mallet_outputs_missing(Keys_FileName, Composition_FileName):
        failed_step = "import-dir" if import_rc != 0 else "train-topics"
        mb.showwarning(
            title="MALLET FATAL error",
            message="MALLET has not produced the expected Keys and Composition files (the "
            + failed_step
            + " step failed; see the command line for MALLET's own message). It looks like MALLET "
            "did NOT run.",
        )
        return
    header = ["Topic #", "Weight", "Keywords"]
    Keys_FileName = file_converter_util.tsv_converter(GUI_util.window, Keys_FileName, outputDir, header)
    Topic_Weight_in_Document = [f"Topic #{i} Weight in Document" for i in range(numTopics)]
    header = ["Document ID", "Document"]
    header.extend(Topic_Weight_in_Document)
    Composition_FileName = file_converter_util.tsv_converter(GUI_util.window, Composition_FileName, outputDir, header)
    # Composition files from MALLET contain file:

    df = csv_words_util.read_csv(Composition_FileName, encoding="utf-8", on_bad_lines="skip")
    # new_df = df[df['Document'].isin(included_tags)]
    # import IO_csv_util
    # item = IO_csv_util.dressFilenameForCSVHyperlink(item)
    # # save new Composition file
    # IO_csv_util.df_to_csv(GUI_util.window, df, Composition_FileName, headers=header, index=False,
    #                       language_encoding='utf-8')
    filesToOpen.append(Keys_FileName)
    filesToOpen.append(Composition_FileName)

    if chartPackage != "No charts":
        # the MALLET files do not have headers to be able to use charts_util.visualize_chart

        # this plot s commented out because it requires hover-over effects not completed in statistics_csv
        #   substituted with the heatmap
        # columns_to_be_plotted_xAxis=[]
        # columns_to_be_plotted_yAxis=[]
        # for i in range(2, numTopics):
        #     columns_to_be_plotted_yAxis.append([1, i])
        #
        # hover_label=[]
        # chart_title = 'MALLET Topics\nTopic Contribution to Document'
        # xAxis = 'Document'
        # yAxis = 'Topic weight in document'
        #
        # outputFiles = charts_util.run_all(columns_to_be_plotted_yAxis, Composition_FileName, outputDir,
        #                                           'MALLET_TM',
        #                                           chartPackage=chartPackage,
        #                                           dataTransformation=dataTransformation,
        #                                           chart_type_list=["bar"],
        #                                           chart_title=chart_title,
        #                                           column_xAxis_label_var=xAxis,
        #                                           hover_info_column_list=hover_label,
        #                                           count_var=0,
        #                                           column_yAxis_label_var=yAxis)
        #
        # if outputFiles!=None:
        #     if isinstance(outputFiles, str):
        #         filesToOpen.append(outputFiles)
        #     else:
        #         filesToOpen.extend(outputFiles)

        columns_to_be_plotted_xAxis = []
        columns_to_be_plotted_yAxis = [[0, 1]]
        hover_label = [2]
        chart_title = "MALLET Topics (Topic Weight by Topic)"
        xAxis = "Topic #"
        yAxis = "Topic weight"

        outputFiles = charts_util.run_all(
            columns_to_be_plotted_yAxis,
            Keys_FileName,
            outputDir,
            "MALLET_TM",
            chartPackage=chartPackage,
            dataTransformation=dataTransformation,
            chart_type_list=["bar"],
            chart_title=chart_title,
            column_xAxis_label_var=xAxis,
            hover_info_column_list=[],  # hover_label,
            count_var=0,
            column_yAxis_label_var=yAxis,
        )

        if outputFiles != None:
            if isinstance(outputFiles, str):
                filesToOpen.append(outputFiles)
            else:
                filesToOpen.extend(outputFiles)

    # Composition_FileName, Keys_FileName

    outputFiles = charts_util.MALLET_heatmap(
        Composition_FileName,
        Keys_FileName,
        outputDir,
        fig_set={"figure.figsize": (8, 6), "figure.dpi": 300},
        show_topics=True,
    )

    if outputFiles != None:
        if isinstance(outputFiles, str):
            filesToOpen.append(outputFiles)
        else:
            filesToOpen.extend(outputFiles)

    # THE TOPICS IN THE pyLDAvis VIEW - the page the Gensim topic modeling tool writes - from MALLET's own
    # --output-state file (topic_modeling_mallet_ldavis_util; Gensim 4 dropped its LdaMallet wrapper)
    try:
        import topic_modeling_mallet_ldavis_util

        ldavis_page = topic_modeling_mallet_ldavis_util.mallet_to_ldavis(
            Compressed_FileName, os.path.join(outputDir, "NLP-MALLET_topics_pyLDAvis.html")
        )
        if ldavis_page:
            filesToOpen.append(ldavis_page)
    except Exception as e:
        mb.showwarning(
            title="MALLET topics view", message="The MALLET topics were not drawn in the pyLDAvis view:\n\n" + str(e)
        )

    if openOutputFiles == True:
        IO_files_util.OpenOutputFiles(GUI_util.window, openOutputFiles, filesToOpen, outputDir)
        filesToOpen = []  # to avoid opening files twice, here and in calling function

    return filesToOpen
