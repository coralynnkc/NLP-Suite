---
title: "Data reduction: HC, NMF and SVD"
---

## Shape of Stories Parameters

### Parameters of the Shape of Stories Tool

Once the selected Shape of Story algorithm starts running, it will ask you for parameter preferences in order to have maximized results depending on your corpus characteristics (Size & Type). Each one of the 3 parameters will give you recommended values computed by the NLP Suite that best suits your corpus. However, you are free to adjust parameters to your convenience if you wish to experiment.

### Window Size

First, it will ask you for the “Window Size” which is the number of sentences the algorithm will use to output a Sentiment Score of a point in the story arc. This has a huge impact on precision but at the same time it can drastically increase running time when too large. A lower Window Size means more points generated for each text but also fewer sentences incorporated in a single point, meaning that each point will be highly sensitive to the sentiment score of a single sentence.

A window with a slider asks you to select the window size, the number of sentences averaged to obtain one point of the story arc. The slider starts at the recommended value, which the message gives; click OK to accept it or move the slider first.

### Sentiment Vector Size

Second, it will ask you for the “Sentiment Vector Size” which is the number of points or “length” of the vector that is computed for each text. A large vector size can lead to overfitting and bad results.

A window with a slider asks you to select the sentiment vector size, the number of values each document will be represented with, again starting at the recommended value.

### Number of Clusters

Finally, it will ask for the number of clusters created by the algorithm. The more clusters you get the more precise your clusters. Too much precision will prevent you from highlighting common trends in your corpus while not enough will only give you superficial results. If you would like to experiment with the number of clusters k, please tick the Best topic estimation checkbox.

To learn more about Best topic estimation, read [Shape of stories: choosing the number of topics](<TIPS_NLP_Shape of stories_Best topic estimation.pdf>).

A window with a slider asks you to select the number of clusters (modes), starting at the recommended value.

**References**

Burrows, J.F. 1987. “Word-Patterns and Story-Shapes: The Statistical Analysis of Narrative Style.” _Literary and Linguistic Computing_, Vol. 2, No. 2, pp. 61-70.

Franzosi, Roberto. 2004. _From Words to Numbers_. Cambridge, UK: Cambridge University Press.

Franzosi, Roberto. 2010. _Quantitative Narrative Analysis_. Thousand Oaks, CA: Sage.

Reagan, Andrew J., Lewis Mitchell, Dilan Kiley, Christopher M. Danforth, and Peter Sheridan Dodds. 2016. “The Emotional Arcs of Stories Are Dominated by Six Basic Shapes.” _EPJ Data Science_, Vol. 5, No. 31, pp. 1-12.

Vonnegut, Kurt. [Shape of Stories (YouTube)](https://www.youtube.com/watch?v=oP3c1h8v2ZQ)

Vonnegut, Kurt. [Shape of Stories lecture (YouTube)](https://www.youtube.com/watch?v=GOGru_4z1Vc)

Vonnegut, Kurt. 2005. “Here is a Lesson in Creative Writing.” In: pp. 23-28, Kurt Vonnegut, _A Man Without a Country_, edited by Daniel Simon. New York: Seven Stories Press.

## Hierarchical Clustering (HC)

### What is Hierarchical Clustering?

Hierarchical clustering is an algorithm that groups similar objects into clusters. In the NLP Suite it groups texts with similar Sentiment Analysis Score patterns together. The endpoint is a set of clusters, where each cluster is distinct from each other cluster, and the objects within each cluster are broadly similar to each other.

The way the algorithm works is that it iteratively identifies the 2 most similar clusters and merges them together until a tree is created. This tree is called a Dendrogram.

![](media/TIPS_NLP_Data_reduction_algorithms/02-0001-05.png)

![](media/TIPS_NLP_Data_reduction_algorithms/02-0001-06.png)

Images from Tim Bock, Displayr (see References).

### Output

#### Dendrogram

The first plot produced by the HC algorithm is the Dendrogram which shows hierarchies between clusters. It allows you to judge which clusters have strong links between themselves and which are far away in terms of sentiment analysis.

(Here and below: the ten sample stories and newspaper articles of the NLP Suite, scored with Stanza.)

![](media/TIPS_NLP_Data_reduction_algorithms/02-dendrogram.png)

One issue with the dendrogram is that it is very hard to read when you have a large corpus.

#### HC Clusters graphs

HC Clusters are displayed in the NLP Suite by line plots. Each Blue line represents a single text while the red line represents the general trend of the cluster.

![](media/TIPS_NLP_Data_reduction_algorithms/02-hc_cluster_1.png)

It is important to notice that the x-axis corresponds to the vector size set up by the user before running the algorithm and the y-axis is the sentiment score. One graph will be created for each cluster.

#### HC Clusters Subplots

The subplots generated let you have separated graphs for each text in your cluster. These subplots are ideal if you want to do closer reading onto a single text.

![](media/TIPS_NLP_Data_reduction_algorithms/02-hc_cluster_1_subplot.png)

#### csv

In addition to the 3 above graphs, you can use the csv file _Hierarchical Clustering Documents.csv_ (in the HC_cluster subfolder of your output directory) to find the content of each cluster.

| Cluster ID | Original File Name |
|---|---|
| Cluster 1 | Barkskins_Annie Proulx_William T Vollmann_06-17-2016.txt |
| Cluster 1 | Murphy - Miracles thicker than fog.txt |
| Cluster 1 | The Three Little Pigs.txt |
| Cluster 2 | Career of Evil_JK Rowling_Charles Finch_10-29-2015.txt |
| Cluster 2 | Professor Dumbass.txt |
| Cluster 2 | The Fixer_Joseph Finder_Ken Tucker_06-10-2015.txt |
| Cluster 3 | Faulkner - Dry September.txt |
| Cluster 3 | Sweetbitter_Stephanie Danler_Gabrielle Hamilton_05-24-2016.txt |
| Cluster 4 | A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt |
| Cluster 4 | Bunin - Gentle breath.txt |

The csv file contains the Cluster ID of each text as well as the directory of the original .txt file and the directory of the Sentiment Scores of the .txt file. You can use the csv file generated to find the content of each cluster (the file name and cluster number) for the HC results.

### References

Burrows, J.F. 1987. “Word-Patterns and Story-Shapes: The Statistical Analysis of Narrative Style.” _Literary and Linguistic Computing_, Vol. 2, No. 2, pp. 61-70.

Franzosi, Roberto. 2004. _From Words to Numbers_. Cambridge, UK: Cambridge University Press.

Franzosi, Roberto. 2010. _Quantitative Narrative Analysis_. Thousand Oaks, CA: Sage.

Reagan, Andrew J., Lewis Mitchell, Dilan Kiley, Christopher M. Danforth, and Peter Sheridan Dodds. 2016. “The Emotional Arcs of Stories Are Dominated by Six Basic Shapes.” _EPJ Data Science_, Vol. 5, No. 31, pp. 1-12.

Vonnegut, Kurt. [Shape of Stories (YouTube)](https://www.youtube.com/watch?v=oP3c1h8v2ZQ)

Vonnegut, Kurt. [Shape of Stories lecture (YouTube)](https://www.youtube.com/watch?v=GOGru_4z1Vc)

Vonnegut, Kurt. 2005. “Here is a Lesson in Creative Writing.” In: pp. 23-28, Kurt Vonnegut, _A Man Without a Country_. Edited by Daniel Simon. New York: Seven Stories Press.

Bock, T. (2022, January 17). _What is hierarchical clustering?_ Displayr. Retrieved April 16, 2022, from [displayr.com](https://www.displayr.com/what-is-hierarchical-clustering/)

## Non-Negative Matrix Factorization (NMF)

### What is Non-Negative Matrix Factorization (NMF)?

Non-negative matrix factorization (NMF) is a group of algorithms in multivariate analysis and linear algebra where a matrix V is factorized into two matrices W and H, with the property that all three matrices have no negative elements. This non-negativity makes the resulting matrices easier to inspect.

### Clustering in NMF

Non-Negative Matrix Factorization (NMF) is an unsupervised technique which means that there are no labeling of clusters that the model will be trained on. The way it works is that, NMF decomposes high-dimensional vectors into a lower-dimensional representation. These lower-dimensional vectors are non-negative which also means their coefficients are non-negative. Using the original matrix V, NMF will give you two matrices (W and H). W gathers the clusters found and H is the coefficients (weights) for those clusters. In other words, V is the table of sentiment scores (computed with the package selected in the Shape of Stories GUI, BERT by default), W holds the clusters and H the weight of each cluster in each text.

$$V_{(:,j)} \approx \sum_{i=1}^{k} W_{(:,i)} \, H_{(i,j)}, \qquad W \ge 0,\; H \ge 0$$

where $V_{(:,j)}$ is the $j$-th document, $W_{(:,i)}$ the $i$-th cluster (a typical story shape) and $H_{(i,j)}$ the importance of cluster $i$ in document $j$.

### Output

The NLP Suite produces 2 different output graphs for each cluster: a main plot showing NMF sentiment score throughout each cluster and a more precise subplot that shows distinct sentiment score for each text in each cluster.

### NMF Clusters plots

NMF Clusters are displayed in the NLP Suite by line plots. Each Blue line represents a single text while the red line represents the general trend of the cluster.

![](media/TIPS_NLP_Data_reduction_algorithms/03-nmf_cluster_2.png)

It is important to notice that the x-axis corresponds to the vector size set up by the user before running the algorithm and the y-axis is the sentiment score. One graph will be created for each cluster.

### NMF Clusters Subplots

The subplots generated let you have separated graphs for each text in your cluster. These subplots are ideal if you want to do closer reading onto a single text.

![](media/TIPS_NLP_Data_reduction_algorithms/03-nmf_cluster_2_subplot.png)

(The first four of the cluster's five texts.)

### csv

In addition to the 2 above graphs, you can use the csv file generated to find the content of each cluster in _NMF_Documents.csv_ (in the NMF_cluster subfolder of the output directory)

| Cluster ID | Original File Name |
|---|---|
| Cluster 1 | Barkskins_Annie Proulx_William T Vollmann_06-17-2016.txt |
| Cluster 1 | The Three Little Pigs.txt |
| Cluster 2 | Career of Evil_JK Rowling_Charles Finch_10-29-2015.txt |
| Cluster 2 | Murphy - Miracles thicker than fog.txt |
| Cluster 2 | Professor Dumbass.txt |
| Cluster 2 | Sweetbitter_Stephanie Danler_Gabrielle Hamilton_05-24-2016.txt |
| Cluster 2 | The Fixer_Joseph Finder_Ken Tucker_06-10-2015.txt |
| Cluster 3 | Faulkner - Dry September.txt |
| Cluster 4 | A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt |
| Cluster 4 | Bunin - Gentle breath.txt |

The csv file contains the Cluster ID of each text as well as the directory of the original .txt file and the directory of the Sentiment Scores of the .txt file. You can use the csv file generated to find the content of each cluster (the file name and cluster number) for the NMF results.

### References

Burrows, J.F. 1987. “Word-Patterns and Story-Shapes: The Statistical Analysis of Narrative Style.” _Literary and Linguistic Computing_, Vol. 2, No. 2, pp. 61-70.

Franzosi, Roberto. 2004. _From Words to Numbers_. Cambridge, UK: Cambridge University Press.

Franzosi, Roberto. 2010. _Quantitative Narrative Analysis_. Thousand Oaks, CA: Sage.

Reagan, Andrew J., Lewis Mitchell, Dilan Kiley, Christopher M. Danforth, and Peter Sheridan Dodds. 2016. “The Emotional Arcs of Stories Are Dominated by Six Basic Shapes”. _EPJ Data Science_, Vol. 5, No. 31, pp. 1-12.

Vonnegut, Kurt. [Shape of Stories (YouTube)](https://www.youtube.com/watch?v=oP3c1h8v2ZQ)

Vonnegut, Kurt. [Shape of Stories lecture (YouTube)](https://www.youtube.com/watch?v=GOGru_4z1Vc)

Vonnegut, Kurt. 2005. “Here is a Lesson in Creative Writing.” In: pp. 23-28, Kurt Vonnegut, _A Man Without a Country. Edited by Daniel Simon._ New York: Seven Stories Press.

Salgado, R. (2020, April 16). _Topic modeling articles with NMF_. Medium. Retrieved April 17, 2022, from [towardsdatascience.com](https://towardsdatascience.com/topic-modeling-articles-with-nmf-8c6b2a227a45)

## Singular Value Decomposition (SVD)

### What is Singular Value Decomposition?

The Singular Value Decomposition (SVD) of a matrix is a factorization of that matrix into three matrices. It has some interesting algebraic properties and conveys important geometrical and theoretical insights about linear transformations.

The SVD of the m × n matrix A is given by the formula:

$$A = U \Sigma V^T$$

where:

- U: m × m orthogonal matrix

- Σ: m × n diagonal matrix with nonnegative real entries on the diagonal.

- Vᵀ: n × n orthogonal matrix

![](media/TIPS_NLP_Data_reduction_algorithms/04-0001-10.png)

The goal of SVD is to reduce the dimension of your problem in order to get rid of any noise impacting your analysis. If A is a matrix representing some dataset, in our case the table of sentiment scores of each document (computed by default with BERT), and you provide a small integer k, then the singular value decomposition computes the rank k matrix Aₖ which best approximates A. And since now we’re comfortable identifying a data matrix with the subspace defined by the data, this is the same thing as finding the k-dimensional subspace of the sentiments scores in A which is the best approximation of the data. Here k would be the number of clusters.

### Output

#### Positive & Negative Decomposition graphs

In the NLP Suite, the Singular Value decomposition is displayed by two plots per cluster (SVD_Positive_cluster_N.png and SVD_Negative_cluster_N.png) showing the Sentiment Score breakdown done by the decomposition. SVD has broken down sentiment scores into positive and negative sentiment scores for each cluster.

Here is a quick preview of the output of the Shape of Stories tool for a single cluster:

![](media/TIPS_NLP_Data_reduction_algorithms/04-svd_positive_1.png)

![](media/TIPS_NLP_Data_reduction_algorithms/04-svd_negative_1.png)

You will notice that unsurprisingly Negative and Positive decomposition seem to follow opposite symmetric path which is to be expected since they model opposite sentiments!

#### csv

In addition to the 2 above graphs, you can use the csv file generated to find the content of each cluster in both the Positive and Negative Decompositions _SVD_Positive_Documents.csv_ and _SVD_Negative_Documents.csv_.

_SVD_Positive_Documents.csv_ for the ten sample texts:

| Cluster ID | Original File Name |
|---|---|
| Cluster 1 | Career of Evil_JK Rowling_Charles Finch_10-29-2015.txt |
| Cluster 1 | Professor Dumbass.txt |
| Cluster 1 | Sweetbitter_Stephanie Danler_Gabrielle Hamilton_05-24-2016.txt |
| Cluster 1 | The Fixer_Joseph Finder_Ken Tucker_06-10-2015.txt |
| Cluster 2 | The Three Little Pigs.txt |
| Cluster 3 | A Spool of Blue Thread_Anne Tyler_Rebecca Pepper Sinkler_02-13-2015.txt |
| Cluster 4 | Barkskins_Annie Proulx_William T Vollmann_06-17-2016.txt |
| Cluster 4 | Bunin - Gentle breath.txt |
| Cluster 4 | Faulkner - Dry September.txt |
| Cluster 4 | Murphy - Miracles thicker than fog.txt |

The csv file has three columns: Cluster ID, Sentiment Score File Name (the csv of the document’s sentiment scores) and Original File Name (the .txt document), both written as links to the files. You can use the csv file generated to find the content of each cluster (the file name and cluster number) for the SVD results.

### References

Burrows, J.F. 1987. “Word-Patterns and Story-Shapes: The Statistical Analysis of Narrative Style.” _Literary and Linguistic Computing_, Vol. 2, No. 2, pp. 61-70.

Franzosi, Roberto. 2004. _From Words to Numbers_. Cambridge, UK: Cambridge University Press.

Franzosi, Roberto. 2010. _Quantitative Narrative Analysis_. Thousand Oaks, CA: Sage.

Reagan, Andrew J., Lewis Mitchell, Dilan Kiley, Christopher M. Danforth, and Peter Sheridan Dodds. 2016. “The Emotional Arcs of Stories Are Dominated by Six Basic Shapes”. _EPJ Data Science_, Vol. 5, No. 31, pp. 1-12.

Vonnegut, Kurt. [Shape of Stories (YouTube)](https://www.youtube.com/watch?v=oP3c1h8v2ZQ)

Vonnegut, Kurt. [Shape of Stories lecture (YouTube)](https://www.youtube.com/watch?v=GOGru_4z1Vc)

Vonnegut, Kurt. 2005. “Here is a Lesson in Creative Writing.” In: pp. 23-28, Kurt Vonnegut, _A Man Without a Country_. Edited by Daniel Simon. New York: Seven Stories Press.

Nakagome, S. (2019, February 10). _Linear Algebra 101 - part 9: Singular value decomposition (SVD)_. Medium. Retrieved April 17, 2022, from [medium.com](https://medium.com/sho-jp/linear-algebra101-part-9-singular-value-decomposition-svd-a6c53ed2319e)
