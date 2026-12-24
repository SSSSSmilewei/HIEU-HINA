> This page is the original English text of the UC Berkeley Data 100 course notes (ds100.org/course-notes; © UC Berkeley Data 100 course staff, CC BY-NC-ND 4.0), assembled by our generation script from the official source repository (github.com/DS-100/course-notes) without rewriting: markdown cells are kept verbatim, code cells are placed in fenced blocks, text cell outputs follow the code, and image-only outputs are omitted. The Chinese translation shown alongside is machine-assisted by the HINA Association and spot-checked; it is unofficial—for any discrepancy the English original is authoritative. Both are provided for internal, non-commercial study within our school only and must not be redistributed.



> **note — Learning Outcomes**
> * Recognize the value of feature engineering as a tool to improve model performance
> * Implement polynomial feature generation and One-hot Encoding
> * Understand the interactions between model complexity, model variance, and training error

At this point, we've grown quite familiar with the modeling process. We've introduced the concept of loss, used it to fit several types of models, and, most recently, extended our analysis to multiple regression. Along the way, we've forged our way through the mathematics of deriving the optimal model parameters in all its gory detail. It's time to make our lives a little easier – let's implement the modeling process in code!

In this lecture, we'll explore two techniques for model fitting:

1. Translating our derived formulas for regression to `Python`
2. Using `Python`'s `sklearn` package

With our new programming frameworks in hand, we will also add sophistication to our models by introducing more complex features to enhance model performance.

## Feature Engineering

> **tip — Motivation**
> At this point in the course, we've equipped ourselves with some powerful techniques to build and optimize models. We've explored how to develop models of multiple variables, as well as how to transform variables to help **linearize** a dataset and fit these models to maximize their performance.
>
> All of this was done with one major caveat: the regression models we've worked with so far are all **linear in the input variables**. We've assumed that our predictions should be some combination of linear variables. While this works well in some cases, the real world isn't always so straightforward. We'll learn an important method to address this issue – feature engineering – and consider some new problems that can arise when we do so.

Feature engineering is the process of *transforming* raw features into *more informative features* that can be used in modeling or EDA tasks and improve model performance.

Feature engineering allows you to:

* Capture domain knowledge 
* Express non-linear relationships using linear models
* Use non-numeric (qualitative) features in models

### Feature Functions

A **feature function** describes the transformations we apply to raw features in a dataset to create a design matrix of transformed features (typically denoted as $\Phi$). When we apply the feature function to our original dataset $\mathbb{X}$, the result, $\Phi(\mathbb{X})$, is a transformed design matrix ready to be used in modeling. 

For example, we might design a feature function that computes the square of an existing feature and adds it to the design matrix. In this case, our existing matrix $[x]$ is transformed to $[x, x^2]$. Its *dimension* increases from 1 to 2. Often, the dimension of the *featurized* dataset increases as seen here.

![In this example, applying a feature function adds a column to the dataset.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/phi.png)

The new features introduced by the feature function can then be used in modeling. Often, we use the symbol $\phi_i$ to represent transformed features after feature engineering. 

$$
\begin{aligned}
\hat{y} &= \theta_0 + \theta_1 x + \theta_2 x^2 \\
\hat{y} &= \theta_0 + \theta_1 \phi_1 + \theta_2 \phi_2
\end{aligned}
$$

In matrix notation, the symbol $\Phi$ is sometimes used to denote the design matrix after feature engineering has been performed. Note that in the usage below, $\Phi$ is now a feature-engineered matrix, rather than a function.

$$\hat{\mathbb{Y}} = \Phi \theta$$

More formally, we describe a feature function as transforming the original $\mathbb{R}^{n \times p}$ dataset $\mathbb{X}$ to a featurized $\mathbb{R}^{n \times p'}$ dataset $\mathbb{\Phi}$, where $p'$ is typically greater than $p$. 

$$\mathbb{X} \in \mathbb{R}^{n \times p} \longrightarrow \Phi \in \mathbb{R}^{n \times p'}$$

### One-Hot Encoding
A particularly powerful use of feature engineering is to allow us to perform regression on non-numeric features. **One-hot encoding** is a feature engineering technique that generates numeric features from categorical data, allowing us to use our usual methods to fit a regression model on the data.

To illustrate how this works, we'll refer back to the `tips` dataset from previous lectures. Consider the `"day"` column of the dataset:

<details>
<summary>Click to see the code</summary>

```python
import numpy as np
import seaborn as sns
import polars as pl
import sklearn.linear_model as lm
tips = pl.from_pandas(sns.load_dataset("tips"))
tips.head()
```

</details>

```python
import numpy as np
import seaborn as sns
import polars as pl
import sklearn.linear_model as lm
tips = pl.from_pandas(sns.load_dataset("tips"))
tips.head()
```

```
   total_bill   tip     sex smoker  day    time  size
0       16.99  1.01  Female     No  Sun  Dinner     2
1       10.34  1.66    Male     No  Sun  Dinner     3
2       21.01  3.50    Male     No  Sun  Dinner     3
3       23.68  3.31    Male     No  Sun  Dinner     2
4       24.59  3.61  Female     No  Sun  Dinner     4
```

At first glance, it doesn't seem possible to fit a regression model to this non-numeric data – we can't directly perform any mathematical operations on the entry "Sun". 
  
To resolve this, we instead create a new table with a feature for each unique value in the original `"day"` column. We then iterate through the `"day"` column. For each entry in `"day"` we fill the corresponding feature in the new table with 1. All other features are set to 0.

![Illustration of one hot encoding.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/ohe.png)

<br> 

In short, each category of a categorical variable gets its own feature
<ul>
   <li>
      Value = 1 if a row belongs to the category
   </li>
   <li>
      Value = 0 otherwise
   </li>
</ul>

The `OneHotEncoder` class of `sklearn` ([documentation](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.OneHotEncoder.html#sklearn.preprocessing.OneHotEncoder.get_feature_names_out)) offers a quick way to perform this one-hot encoding. You will explore its use in detail in the lab. For now, recognize that we follow a very similar workflow to when we were working with the `LinearRegression` class: we initialize a `OneHotEncoder` object, fit it to our data, and finally use `.transform()` to apply the fitted encoder.

```python
from sklearn.preprocessing import OneHotEncoder

# Initialize a OneHotEncoder object
ohe = OneHotEncoder()

# Fit the encoder
ohe.fit(tips[["day"]])

# Use the encoder to transform the raw "day" feature
encoded_day = ohe.transform(tips[["day"]]).toarray()
encoded_day_df = pl.DataFrame(encoded_day, schema=list(ohe.get_feature_names_out()))

encoded_day_df.head()
```

```
   day_Fri  day_Sat  day_Sun  day_Thur
0      0.0      0.0      1.0       0.0
1      0.0      0.0      1.0       0.0
2      0.0      0.0      1.0       0.0
3      0.0      0.0      1.0       0.0
4      0.0      0.0      1.0       0.0
```

The one-hot encoded features can then be used in the design matrix to train a model:

![Design matrix showing raw features highlighted separately from one-hot encoded features.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/ohemodel.png)

$$\hat{y} = \theta_1 (\text{total}\_\text{bill}) + \theta_2 (\text{size}) + \theta_3 (\text{day}\_\text{Fri}) + \theta_4 (\text{day}\_\text{Sat}) + \theta_5 (\text{day}\_\text{Sun}) + \theta_6 (\text{day}\_\text{Thur})$$

Or in shorthand:

$$\hat{y} = \theta_{1}\phi_{1} + \theta_{2}\phi_{2} + \theta_{3}\phi_{3} + \theta_{4}\phi_{4} + \theta_{5}\phi_{5} + \theta_{6}\phi_{6}$$

Now, the `day` feature (or rather, the four new boolean features that represent day) can be used to fit a model.

Using `sklearn` to fit the new model, we can determine the model coefficients, allowing us to understand how each feature impacts the predicted tip.

```python
from sklearn.linear_model import LinearRegression
data_w_ohe = tips.select(["total_bill", "size"]).hstack(encoded_day_df)
ohe_model = lm.LinearRegression(fit_intercept=False) #Tell sklearn to not add an additional bias column. Why?
ohe_model.fit(data_w_ohe, tips["tip"])

pl.DataFrame({"Feature":data_w_ohe.columns, "Model Coefficient":ohe_model.coef_})
```

```
      Feature  Model Coefficient
0  total_bill           0.092994
1        size           0.187132
2     day_Fri           0.745787
3     day_Sat           0.621129
4     day_Sun           0.732289
5    day_Thur           0.668294
```

For example, when looking at the coefficient for `day_Fri`, we can interpret it as the predicted tip for a $0 bill with 0 customers on Friday. This is not a very useful interpretation!

When one-hot encoding, keep in mind that any set of one-hot encoded columns will always sum to a column of all ones, representing the bias column. More formally, the bias column is a linear combination of the OHE columns.

![Illustration of how the original data is transformed with one hot encoding and a bias column.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/bias.png)

We must be careful not to include this bias column in our design matrix. Otherwise, there will be linear dependence in the model, meaning $\mathbb{X}^{\top}\mathbb{X}$ would no longer be invertible, and our OLS estimate $\hat{\theta} = (\mathbb{X}^{\top}\mathbb{X})^{-1}\mathbb{X}^{\top}\mathbb{Y}$ fails.

To resolve this issue, we simply omit one of the one-hot encoded columns *or* we do not include an intercept term. The adjusted design matrices are shown below.

![Illustration of removing one of the columns from one hot encoding or the bias column.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/remove.png)

Either approach works — we still retain the same information because the omitted column is a linear combination of the remaining columns. However, omitting a one-hot encoded column, such as `day_Fri`, and keeping the bias column allows us to interpret the coeffients in a more understandable way. 

Now, the intercept represents the predicted tip for a $0 bill and group size of 0 on the reference day (Friday). The coefficients for other days, like `day_Sat`, represent the predicted difference in tips on Saturday compared to Friday for the same bill and group size. 

### Polynomial Features

We have encountered a few cases now where models with linear features have performed poorly on datasets that show clear *non-linear* curvature. 

As an example, consider the `vehicles` dataset, which contains information about cars. Suppose we want to use the `hp` (horsepower) of a car to predict its `"mpg"` (gas mileage in miles per gallon). If we visualize the relationship between these two variables, we see a non-linear curvature. Fitting a linear model to these variables results in a high (poor) value of MSE. 

$$\hat{y} = \theta_0 + \theta_1 (\text{hp})$$

<details>
<summary>Click to see the code</summary>

```python
vehicles = pl.from_pandas(sns.load_dataset("mpg")).drop_nulls().rename({"horsepower": "hp"}).sort("hp")

X = vehicles[["hp"]]
Y = vehicles["mpg"]

hp_model = lm.LinearRegression()
hp_model.fit(X, Y)
hp_model_predictions = hp_model.predict(X)

import matplotlib.pyplot as plt

sns.scatterplot(data=vehicles, x="hp", y="mpg")
plt.plot(vehicles["hp"], hp_model_predictions, c="tab:red");

print(f"MSE of model with (hp) feature: {((Y - hp_model_predictions)**2).mean()}")
```

</details>

```python
vehicles = pl.from_pandas(sns.load_dataset("mpg")).drop_nulls().rename({"horsepower": "hp"}).sort("hp")

X = vehicles[["hp"]]
Y = vehicles["mpg"]

hp_model = lm.LinearRegression()
hp_model.fit(X, Y)
hp_model_predictions = hp_model.predict(X)

import matplotlib.pyplot as plt

sns.scatterplot(data=vehicles, x="hp", y="mpg")
plt.plot(vehicles["hp"], hp_model_predictions, c="tab:red");

print(f"MSE of model with (hp) feature: {((Y - hp_model_predictions)**2).mean()}")
```

```
MSE of model with (hp) feature: 23.943662938603104
```

As we can see from the plot, the data follows a curved line rather than a straight one. To capture this non-linearity, we can incorporate **non-linear** features. Let's introduce a **polynomial** term, $\text{hp}^2$, into our regression model. The model now takes the form:

$$\hat{y} = \theta_0 + \theta_1 (\text{hp}) + \theta_2 (\text{hp}^2)$$
$$\hat{y} = \theta_0 + \theta_1 \phi_1 + \theta_2 \phi_2$$

How can we fit a model with non-linear features? We can use the exact same techniques as before: ordinary least squares, gradient descent, or `sklearn`. This is because our new model is still a **linear model**. Although it contains non-linear *features*, it is linear with respect to the model *parameters*. All of our previous work on fitting models was done under the assumption that we were working with linear models. Because our new model is still linear, we can apply our existing methods to determine the optimal parameters.

```python
# Add a hp^2 feature to the design matrix
X = vehicles[["hp"]].with_columns((pl.col("hp") ** 2).alias("hp^2"))

# Use sklearn to fit the model
hp2_model = lm.LinearRegression()
hp2_model.fit(X, Y)
hp2_model_predictions = hp2_model.predict(X)

sns.scatterplot(data=vehicles, x="hp", y="mpg")
plt.plot(vehicles["hp"], hp2_model_predictions, c="tab:red");

print(f"MSE of model with (hp^2) feature: {((Y - hp2_model_predictions)**2).mean()}")
```

```
MSE of model with (hp^2) feature: 18.98476890761722
```

Looking a lot better! By incorporating a squared feature, we are able to capture the curvature of the dataset. Our model is now a parabola centered on our data. Notice that our new model's error has decreased relative to the original model with linear features.

### Complexity and Overfitting

We've seen now that feature engineering allows us to build all sorts of features to improve the performance of the model. In particular, we saw that designing a more complex feature (squaring `hp` in the `vehicles` data previously) substantially improved the model's ability to capture non-linear relationships. To take full advantage of this, we might be inclined to design increasingly complex features. Consider the following three models, each of different order (the maximum exponent power of each model):

* Model with order 2: $\hat{y} = \theta_0 + \theta_1 (\text{hp}) + \theta_2 (\text{hp}^2)$
* Model with order 3: $\hat{y} = \theta_0 + \theta_1 (\text{hp}) + \theta_2 (\text{hp}^2) + \theta_3 (\text{hp}^3)$
* Model with order 4: $\hat{y} = \theta_0 + \theta_1 (\text{hp}) + \theta_2 (\text{hp}^2) + \theta_3 (\text{hp}^3) + \theta_4 (\text{hp}^4)$

![Three different plots with different numbers of polynomial terms.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/degree_comparison.png)

As we can see in the plots above, MSE continues to decrease with each additional polynomial term. To visualize it further, let's plot models as the complexity increases from 0 to 7: 

![Comparison of plots with different numbers of polynomial terms.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/degree_comparison2.png)

When we use our model to make predictions on the same data that was used to fit the model, we find that the MSE decreases with each additional polynomial term (as our model gets more complex). The **training error** is the model's error when generating predictions from the same data that was used for training purposes. We can conclude that the training error goes down as the complexity of the model increases. 

![Conceptual plotting of training error. As model complexity increases, training error decreases.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/train_error.png)

This seems like good news – when working on the **training data**, we can improve model performance by designing increasingly complex models. 

> **tip — Math Fact: Polynomial Degrees**
> Given $N$ data points with distinct x-values, we can always find a polynomial of degree $N-1$ that goes through all those points.
>
> For example, there always exists a degree-4 polynomial curve that can perfectly model a dataset of 5 datapoints:
>
> ![Three different datasets consisting of five datapoints. Each dataset is perfectly fit by a degree-4 polynomial curve.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/perfect_poly_fits.png)

However, high model complexity comes with its own set of issues. When building the `vehicles` models above, we trained the models on the *entire* dataset and then evaluated their performance on this same dataset. In reality, we are likely to instead train the model on a *sample* from the population, then use it to make predictions on data it didn't encounter during training. 

Let's walk through a more realistic example. Say we are given a training dataset of just 6 datapoints and want to train a model to then make predictions on a *different* set of points. We may be tempted to make a highly complex model (e.g., degree 5), especially given it makes perfect predictions on the training data as clear on the left. However, as shown in the graph on the right, this model would perform *horribly* on the rest of the population! 

![On the left is the six datapoints with a perfectly fit curve. On the right, the rest of the population is shown and it is clear that the curve does not fit the population.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/complex.png)

This phenomenon is called **overfitting**. The model effectively just memorized the training data it encountered when it was fitted, leaving it unable to **generalize** well to data it didn't encounter during training. This is a problem: we want models that are generalizable to “unseen” data.

Additionally, since complex models are sensitive to the specific dataset used to train them, they have high **variance**. A model with high variance tends to *vary* more dramatically when trained on different datasets. Going back to our example above, we can see our degree-5 model varies erratically when we fit it to different samples of 6 points from `vehicles`. 

![Three different resamples from the above population.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/resamples.png)

We now face a dilemma: we know that we can **decrease training error** by increasing model complexity, but models that are *too* complex do not generalize well. This is because these overly complex models can't be reapplied to new datasets due to **high variance**.

![Illustration of underfitting and overfitting.](https://raw.githubusercontent.com/DS-100/course-notes/main/content/feature_engineering/images/bvt2.png)

We can see that there is a clear trade-off that comes from the complexity of our model. As model complexity increases, the model's error on the training data decreases. At the same time, the model's variance tends to increase.

The takeaway here: we need to strike a balance in the complexity of our models; we want models that are generalizable to "unseen" data. A model that is too simple won't be able to capture the key relationships between our variables of interest; a model that is too complex runs the risk of overfitting. 

This begs the question: how do we control the complexity of a model? Stay tuned for Lecture 18 on Cross-Validation and Regularization!
