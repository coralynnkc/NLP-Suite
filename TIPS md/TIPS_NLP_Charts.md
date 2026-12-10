---
title: "Charts: box plots, bubbles, bars, heat maps, Sankey, sunburst, time mapper, treemaps"
---

## Boxplots

Boxplots are used to show distributions of **numeric** data values. They provide descriptive statistical information at a glance about a group of data’s symmetry, skewness, variance, and outliers. Boxplots can display the **five-number summary** of a set of data: the minimum, first quartile, median, third quartile, and maximum. In a box plot, we draw a box from the first quartile to the third quartile. A vertical line goes through the box at the median.

The NLP Suite provides several options for Boxplots.

The Boxplot tool typically graphs each data point alongside a boxplot produced from the data. The result is a side-by-side frame with a scatter plot and a boxplot. You can change which points are drawn with the “Data” menu in the Boxplot row of the Numeric tab. You will select “all” most often, but you can select “outliers” to examine the data points that might be skewing your data. If you only want the boxplot, without the scatterplot of the points, select “None”.

Suppose that you want a boxplot for the Latitude values you have obtained from running the GIS scripts (here, on the five sample newspaper articles; the two low points are New Zealand and Brazil).

![](media/TIPS_NLP_Charts/01-0001-08.png)

![](media/TIPS_NLP_Charts/01-latitude_all.png)

You can also choose to split data by category, for instance, Latitude by the country the geocoder found (Country from Geocoder), or, with Stanford CoreNLP, by type of NER location tag (COUNTRY, CITY).

![](media/TIPS_NLP_Charts/01-0002-02.png)

By selecting “Split data by category,” you can group the boxplots by a selected CATEGORY field. The CATEGORICAL field you select in “csv file field” becomes the X-axis on which the points are graphed. A second CATEGORICAL field selected in “Color field” adds color to your plots.

![](media/TIPS_NLP_Charts/01-latitude_by_country.png)

![](media/TIPS_NLP_Charts/01-latitude_by_country_color.png)

The following example compares line length (in words) in the HIV in Africa Corpus. All data points were graphed, and the data was not split by category.

![](media/TIPS_NLP_Charts/01-0003-02.png)

The user can observe that there is a clear outlier. To identify the source of this outlier, you could split the data by Line ID.

![](media/TIPS_NLP_Charts/01-0004-00.png)

## Bubble Chart

### What is a bubble chart?

A bubble chart is a scatter plot with an extra dimension. Like a scatter plot it places each data point at an (x, y) position, but it also varies the size of each point (the “bubble”) to encode a third value, and it can use color for a fourth. It lets you see several variables at once in a single picture.

### When to use it

Use a bubble chart when you want to compare items on two measures and, at the same time, show how large or frequent each item is. For example, plot words by their length (x) against their average sentiment (y), with bubble size showing how often each word occurs; large bubbles sitting high or low jump out immediately.

### The Bubble chart in the NLP Suite

The bubble chart is available in the **Data visualization** GUI (choose **Numeric** as the Kind of chart and **Bubble chart** as the Chart). It reads a csv file and expects:

- **X-axis**: a csv field you select for the horizontal position.

- **Y-axis**: the csv field you select in “csv file field for visualization (Y-axis)” for the vertical position.

- **Bubble size**: the frequency of each value (how many times it occurs); larger counts make larger bubbles.

- **Color (optional)**: tick **Color** and enter an RGB value (e.g. 135, 207, 236) to set the bubble color.

**INPUT:** a csv file containing the fields you want on the two axes.

**OUTPUT:** an interactive Plotly HTML chart that opens in your browser. Hover over any bubble to read its exact values; use the toolbar (top-right) to zoom, pan, or save the chart as a PNG.

### The bubble chart output

The example below plots a corpus’s words by length (x) against their rounded sentiment (y). Each bubble is one (length, sentiment) pair and its size is how many words share that pair, so the large neutral bubbles at short lengths (the frequent function words) stand out at a glance. By default the bubbles are color-coded by the Y-axis value (a color scale appears on the right when Y is a number, a legend when it is text).

![](media/TIPS_NLP_Charts/02-0002-00.png)

_Bubble chart: word length × sentiment, bubble size = frequency (default color-coding by Y value)._

If you tick **Color** and enter an RGB value (e.g. **135, 207, 236**), every bubble is drawn in that single color instead, which is useful for a clean, uniform look or to match a house palette:

![](media/TIPS_NLP_Charts/02-0002-03.png)

_The same chart with a single user-chosen bubble color (RGB 135, 207, 236)._

### How to read it

- **Position (x, y)**: the two measures you chose.

- **Size** is frequency: a bigger bubble means a more frequent value.

- **Color**: the single color you set, or the automatic color-coding by Y value.

Look for bubbles that are unusually large (very frequent) or that sit far from the crowd (outliers on your two measures).

### Tip

Because bubble size encodes frequency, a bubble chart is most useful when values repeat: word counts, category counts, and the like. If every row is unique (frequency 1), all bubbles are the same size and a plain scatter plot is clearer.

### Further readings: more TIPS files

[Sankey charts](<TIPS_NLP_Charts.pdf>)  ·  [Treemaps](<TIPS_NLP_Charts.pdf>)  ·  [Statistical measures: centrality, spread and shape](<TIPS_NLP_Statistical measures.pdf>)

## Multiple bar charts

The Comparative bar charts option compares different datasets across the same categorical measure. It draws one grouped bar chart, with a series of bars for each csv file (the 20 most frequent values in each). To use this tool, the user must have at least two csv files that can be compared to each other. The csv files must have a data column, such as POS, that is shared between them and can be graphed on the bar charts for comparison purposes. Select one of the csv files as input. Choose ‘Categorical’ as the Kind of chart and ‘Comparative bar charts’ as the Chart, choose the field to compare in ‘Y-axis’, then use ‘Add csv file…’ on the same row to add the other csv files to compare (the input csv file is already in the list; at least two files in all; Reset clears the list back to the input file). The output is an html file named NLP_comparative_bar_chart_ followed by the field name (e.g., NLP_comparative_bar_chart_POStag.html). The chart’s legend names each series after its csv file.

There are many applications of this tool, such as comparing CoNLL tables from various datasets. The following example compares the CoNLL tables from a POTUS State of the Union corpus, the sample newspaper articles corpus, and an HIV in Africa corpus. To do this, the three CoNLL tables were added with ‘Add csv file…’ (the + of earlier versions), and POStag was chosen as the field. Each corpus’s bars are named after its csv file in the legend. (The chart below was made with an earlier version, which drew one panel per file and named the series Algorithm 1, 2 and 3.)

![](media/TIPS_NLP_Charts/03-0002-00.png)

## The Colormap/heatmap chart

A colormap, also called heatmap, is a two-dimensional data visualization technique that uses color to represent the magnitude of values in a dataset. The map represents two sets of values (X axis and Y axis) with colors. Typically using a single hue (e.g., blue), value frequencies change in color from lighter to darker hue. **Colormaps should be used for representing information that has ordering (e.g., frequencies).**

## The Colormap/heatmap chart GUI and input csv file

![](media/TIPS_NLP_Charts/04-0001-06.png)

Suppose that you have selected in input the CoNLL table csv file produced by the Stanford CoreNLP neural network parser with the newspaper articles stored in the sampleData subdirectory of the NLP Suite lib directory. The csv file has the following layout.

| ID | Form | Lemma | POS | NER | Head | DepRel | Sentence ID | Document ID | Document |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Picture | picture | VB | O | 0 | ROOT | 1 | 1 | A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt |
| 2 | a | a | DT | O | 7 | det | 1 | 1 | A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt |
| 3 | middle | middle | NN | IDEOLOGY | 5 | compound | 1 | 1 | A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt |
| 4 | - | - | HYPH | IDEOLOGY | 5 | punct | 1 | 1 | A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt |
| 5 | class | class | NN | IDEOLOGY | 7 | compound | 1 | 1 | A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt |
| 6 | American | American | JJ | NATIONALITY | 7 | amod | 1 | 1 | A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt |
| 7 | family | family | NN | O | 1 | obj | 1 | 1 | A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt |

When you choose Categorical as the Kind of chart and Colormap/heatmap as the Chart, like all visualization options of the Suite, if the csv file contains a Document header, it will be automatically selected for convenience, since you may typically want to see how some field values change across documents.

![](media/TIPS_NLP_Charts/04-0002-02.png)

The colormap/heatmap option also allows you to set a limit to the number of rows you want to display not to clutter the chart with too many, perhaps, small values. **The rows displayed will contain the most frequent values.**

Suppose that you select the Document field, leaving blank the search values for all documents, then add the POS (Part of Speech) tag value of NNP (i.e., Proper noun), NER (Named Entity Recognition) tag of PERSON, and Lemma, leaving blank the search values for all Lemma values.

Upon clicking RUN, the algorithm will summarize your selection telling you how it will use your selection.

![](media/TIPS_NLP_Charts/04-0003-00.png)

And here is the resulting chart, with default values (blue hue and top 20 rows only).

![](media/TIPS_NLP_Charts/04-colormap_blue.png)

The darker blues tell you how frequently each Lemma word is used across the different documents.

The Colormap/heatmap row also allows you to change the number of rows displayed (Max rows), the colors to be used, and whether any data transformation is requested (Normalize: Min-Max, Z-score, Square root, Log, Ln).

![](media/TIPS_NLP_Charts/04-0004-03.png)

Of particular significance are the 2 Color checkboxes for lighter and darker colors to be used left to right on the chart.

Click on the lighter color checkbox. It will display the color picker GUI for you (blue as default).

![](media/TIPS_NLP_Charts/04-0005-00.png)

To change the default blue, click on any of the color buttons, e.g., red.

![](media/TIPS_NLP_Charts/04-0006-00.png)

With your mouse or touchpad, select the part of the color area you want to use for the lighter hue, then click OK.

Do the same for the darker red hue.

![](media/TIPS_NLP_Charts/04-colormap_red.png)

In output you will also see a csv file with the dataframe values (colormap_dataframe.csv), where you can see the actual computed frequencies grouped by Document (or whichever group field you would have selected).

| Lemma | A Spool of Blue Thread | Barkskins | Career of Evil | Sweetbitter | The Fixer |
|---|---|---|---|---|---|
| A. | 0 | 0 | 0 | 1 | 0 |
| Abby | 9 | 0 | 0 | 0 | 0 |
| Achille | 0 | 3 | 0 | 0 | 0 |
| Alfred | 0 | 0 | 0 | 1 | 0 |
| Amanda | 1 | 0 | 0 | 0 | 0 |
| Anne | 2 | 0 | 0 | 0 | 0 |
| Annie | 0 | 2 | 0 | 0 | 0 |
| Anthony | 0 | 0 | 0 | 1 | 0 |

## Sankey chart

The Sankey flowchart allows you to visualize the logical flow between either two or three variables of your choice. **The selected variables should be categorical, with few values**. However, unlike other types of categorical charts (e.g., Sunburst or Treemap), the number of values in the variables is not so crucial.

![](media/TIPS_NLP_Charts/05-0002-00.png)

### The Sankey GUI

In the Data Visualization GUI (data_visualization_main), choose ‘Relational’ as the Kind of chart and ‘Sankey’ as the Chart. Select the first field in ‘Field 1’ and the second in ‘Field 2’; for a 3-way flowchart, a third in ‘Field 3’ (leave it at None for two).

You can also specify the number of the most frequent values for each csv file field you’d like to see: 5 or 10 for the first variable, 5, 10 or 20 for the second variable and 5, 10, 20 or 30 for the third variable. **The larger the number of values displayed, the messier the chart may get.**

![](media/TIPS_NLP_Charts/05-0003-01.png)

### Sankey interactive graph

The Sankey chart is displayed as an html, interactive file. You can run your mouse over the boxes or the lines for more information. For example, by hovering over the value “we,” the number of values available will be displayed (1.82k, i.e., 1820), the number of elements to the left (0) and to the right (10) in the flowchart. The lines connecting the selected element (“we”) to other elements in the chart will also be highlighted.

**In a Sankey chart the thickness of connecting lines reflects the frequency of values in the interaction.**

![](media/TIPS_NLP_Charts/05-0004-00.png)

#### Question: Why don’t the lines highlight?

You click on “it” and none of the lines connecting “it” to other elements are highlighted. The reason is that the number of values for “it,” 17, is very small, compared to “we,” and the connecting lines are too thin to be visualized.

![](media/TIPS_NLP_Charts/05-0005-00.png)

##### Moving elements around in the chart area

To better visualize relations between elements in the chart, when you hover over an element, e.g., “it,” you can grab it with the mouse and move it around in the chart area.

![](media/TIPS_NLP_Charts/05-0006-00.png)

The problem is that when you release the mouse, the element goes back to its original position in the chart.

#### Locking elements in a new position in the chart area

To ensure that the new position for an element is saved, while holding the mouse down on a moved element, hit the fn key+any key to save the new position.

## Sunburst Pie Chart

The Sunburst pie chart, known by multiple names such as **ring chart** and **radial treemap**, is used to visualize a hierarchical dataset. It shows hierarchy through **a series of concentric rings**, where **each ring corresponds to a level in the hierarchy. Each ring is segmented proportionally to represent its constituent details**.

![](media/TIPS_NLP_Charts/06-0002-00.png)

### The Sunburst pie chart GUI and input csv file

Suppose that you want to visualize the values of the NER PERSON for the corpus of Chinese Government Work Reports (CGWR). The filenames in the corpus (e.g., 1954_Mao_Zhou.txt) contain the year of the report (e.g., 1954), the name of the President (e.g., Mao), and the name of the Premier (e.g., Zhou).

![](media/TIPS_NLP_Charts/06-0003-00.png)

In the Data visualization GUI, choose Categorical as the Kind of chart and Sunburst as the Chart. Start by selecting Document in the Field menu and entering, as values, the names embedded in the filenames (Mao, Hu, Jiang, Deng, Xi), then press Add.

![](media/TIPS_NLP_Charts/06-0003-02.png)

Then you press Add (the + in the older window shown here)

![](media/TIPS_NLP_Charts/06-0003-04.png)

Using the Field menu, you select NER, enter PERSON as value and press Add. Then select Word, the field that contains the actual instances of NER PERSON. **You leave the values field blank, so that ALL PERSON values will be used, and press Add.**

![](media/TIPS_NLP_Charts/06-0003-06.png)

You can click on Show to display the combination of csv file field and value entered.

![](media/TIPS_NLP_Charts/06-0004-00.png)

The display tells you that you have selected the files with the following embedded names: Mao, Hu, Jiang, Deng, Xi. Any other csv file record without these names would be ignored (although these are all the Presidents in the corpus, so we do not need to worry about ignoring data), with NER value PERSON, and all the values for Word inside PERSON.

Now you hit RUN to display the following chart.

### The Sunburst pie chart output

And here is the output, the fully interactive html Sunburst pie chart.

![](media/TIPS_NLP_Charts/06-0005-00.png)

You can click on any slice of the pie, the chart will activate. For instance, click on PERSON inside Deng, to obtain a new chart.

![](media/TIPS_NLP_Charts/06-0006-00.png)

Hovering over any part of the chart will display information about that slice.

![](media/TIPS_NLP_Charts/06-0007-00.png)

Click repeatedly at the center core of the pie to return to the original display.

### The Filtering options

By default, the Filtering options is set to **No filtering**. This option allows for all values in the selected variables (i.e., slices in the circles) potentially resulting in very dense circles, depending on the number of values in each slice.

Fixed parameter (default 15) keeps only the 15 most frequent values at each level of the chart.

Propagating parameter (Rate default 3, Base default 15) keeps the Base most frequent values at the first level and multiplies that number by Rate at each deeper level (15, then 45, then 135).

Basically, filtering enables the display of the most frequent values, eliminating the creation of minute slice sections for infrequent values that become invisible to the eye.

## Time mapper

The Time mapper is an animated bar chart that shows the evolution of the frequency of a chosen variable across time. In input, the algorithm requires a csv file with a date column: the field you select in the Date field dropdown or, if you leave it empty, either:

1. a field with header ‘Document’ that has dates embedded in the filenames (e.g., New York Time_10-2-1941);

2. a field with header ‘Date’.

If you select a field in the Date field dropdown, that field is used. Otherwise a field with header ‘Date’ takes precedence over the Document field, even if the filename embeds a date.

In each value, the Time mapper looks for a date written in the format you select (separators may be -, /, . or _), taking the last one when there are several, as at the end of a filename. The NLP Suite's hyperlinked Document columns work as they are. A row with no date in that format (a blank cell, a date written another way, a month above 12) is left out of the chart, and a message says how many rows were left out. A column of years only works with the yyyy format; with yyyy or yyyy-mm, a Daily timeline falls back to years or months.

![](media/TIPS_NLP_Charts/07-0001-08.png)

### Time mapper GUI and input

![](media/TIPS_NLP_Charts/07-0002-00.png)

In the Data visualization GUI, choose Temporal as the Kind of chart and Time mapper as the Chart. The Time mapper requires the selection of:

1. the variable that you want to visualize, in the Y-axis field dropdown; **the selected variable should be categorical, or at least have only a few values not to clutter the output;**

2. the field that holds the dates, in the Date field dropdown (optional), and the format of those dates (the date embedded in the filename under Document, or the Date field) in the Date format dropdown (mm-dd-yyyy, dd-mm-yyyy, yyyy-mm-dd, yyyy-dd-mm, yyyy-mm or yyyy);

3. the desired Timeline (Daily, Monthly or Yearly);

4. whether the output displayed by the visualization algorithm should be cumulative (the Cumulative checkbox).

### Time mapper output

The following example is **yearly cumulative data of the NER variable from the CoNLL table** using the POTUS inaugural addresses and State of the Union speeches.

![](media/TIPS_NLP_Charts/07-0003-00.png)

Once you obtain your output, the triangular button will automatically run through all the dates, the square button will stop the animation, and the cursor underneath the graph will allow you to manually drag the date circle left-right and start visualizing data from the selected date onward. You can also run your mouse over the bars to see the current values of the frequencies.

The values displayed may change as the timeline moves forward, thus DATE is on top, i.e., more frequent than COUNTRY, at some point in time.

![](media/TIPS_NLP_Charts/07-0004-00.png)

## The Treemap chart

The Treemap chart is very similar to the Sunburst pie chart: it shows the same nested categories as boxes instead of rings. In the Data visualization GUI, choose ‘Categorical’ as the Kind of chart and ‘Treemap’ as the Chart. Choose a ‘Field’ (for instance Document) and type its ‘values’ (for instance parts of the filenames), press Add, and repeat for at least one more field. ‘Filtering’ can drop rare items. Each box’s size is the number of rows in that combination; the treemap writes an html chart and a csv of the counts (sunburst_treemap_intermediate.csv). The following Treemap example splits the Harry Potter corpus by book and by sentiment label.

![](media/TIPS_NLP_Charts/08-0001-05.png)

Much like the Sunburst pie chart, you have the option to click on the boxes to zoom into them.

There are many novel uses of the Treemap Tool. For the following example, the tool was used to analyze co-occurring adjectives for the word “government” in a POTUS State of the Union Corpus. The word “government” and its co-occurring adjectives was searched for using the CoNLL search function. With the Treemap Tool, the co-occurring adjectives were split by President. At the top of each same-colored group of boxes you can observe the name of a different president (Roosevelt, Taft, Tyler, Wilson, Taylor, Truman, Washington, and Trump). The individual boxes are the adjectives that co-occurred with that specific president’s usage of the word “government”.

![](media/TIPS_NLP_Charts/08-0002-00.png)

If your files encode date in their file name, you can also use the Treemap to separate by date. In this example, co-occurrences for “HIV” are examined in the HIV in Africa Corpus, which was collected in 2005, 2008, and 2014. The co-occurring verbs for the word “HIV” are graphed across the three years.

![](media/TIPS_NLP_Charts/08-0002-02.png)
