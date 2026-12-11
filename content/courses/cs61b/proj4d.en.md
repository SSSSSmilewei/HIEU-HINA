# Project 4D: Wordnet (k!=0)

> This page is the original English text of the official CS 61B Spring 2026 project page "Project 4D: Wordnet (k!=0)" on sp26.datastructur.es, shown alongside the Chinese translation. Code is kept verbatim.

> There’s been a change in the project 4CD specs, splitting it up into multiple pages. There are NO new requirements for the project and the autograder/skeleton code is the same as before, so if you have already completed the project, you don’t need to do anything!

> *Lectures needed for this project:*
>
> - Lecture 17 (Extends, Sets, Maps, and BSTs)
> - Lectures 21, 22 (Graph Traversals and Implementations)
>
> *Partner policy:* No partners. Discussing ideas with other students is allowed, but code sharing is not allowed, and the solutions you submit should be your own work! More details on [the policies page](https://sp26.datastructur.es/policies/#collaboration-policy).
>
> *LLM policy:* LLMs should not write any of the code that you turn in. See more info in [the LLM policies page](https://sp26.datastructur.es/policies/#llm-policy) for more details.

In this project, you’ll complete your implementation to Wordnet by handling the `k != 0` case.

## Setup

You will be re-using your `proj4cd` folder that you created when setting up Project 4C. In other words, there’s no new code to pull from the skeleton nor are there any new data files you need to download.

## Handling `k != 0`

In Project 4C, we handled the situation where `k = 0`, which is the default value when the user does not enter a `k` value.

Your final objective is to handle the case where the user enters `k`. `k` represents the maximum number of hyponyms that we want in our output. For example, if someone enters the word “dog”, and then enters `k = 5`, your code would return exactly 5 words.

To choose the 5 hyponyms, you should return the `k` words which occurred the most times in the time range requested. For example, if someone entered `words = "food, cake"`, `startYear = 1950`, `endYear = 1990`, and `k = 5`, then you would find the 5 most popular words in that time period that are hyponyms of both food and cake. Here, the popularity is defined as the total number of times the word appears over the entire time period. **The autograder will not have any cases where there are ties and ties can be broken arbitrarily/randomly.**

The words should then be returned in alphabetical order. In this case, the answer is `[cake, cookie, kiss, snap, wafer]` if we’re using `word_history_size14377.csv`, `synsets_size82191.txt`, and `hyponyms_size82191.txt`.

> Be sure you are getting the words that appear with the highest counts, not the highest weights. Otherwise, you will run into issues that are very difficult to debug!

It might be hard to figure out the hyponyms of words with `k != 0` on the big files, so we are providing data that is easier to visualize! Below, you’ll see a modified version of EECS class requirements, inspired by [HKN](https://hkn.eecs.berkeley.edu/courseguides). We have also provided the data that represents the graph below (`word_history_eecs.csv`, `hyponyms_eecs.txt`, `synsets_eecs.txt`). If someone entered `words = ["CS61A"]`, `startYear = 2010`, `endYear = 2020`, and `k = 4`, you should receive `"[CS170, CS61A, CS61B, CS61C]"`. This `word_history_eecs.csv` is a bit different from the previous one since it has values with the same frequencies. We highly recommend that you take a look at `word_history_eecs.csv`. While you are designing your implementation, keep in mind that we can give you words with the same frequencies (just that you don’t need to break ties for words with the same frequency).

Embedded diagram (Figma): <https://www.figma.com/embed?embed_host=share&url=https%3A%2F%2Fwww.figma.com%2Ffile%2FFw2oz5FIMrFRhh9yL8Ylun%2F2C%3Ftype%3Ddesign%26node-id%3D0%253A1%26mode%3Ddesign%26t%3Dn6fDDOrwY4Lb9Gbi-1>

> The EECS-course guide is not available on the interactive web staff solution so it won’t return anything if you give the input `CS61A`. However, the autograder will provide the query information and expected response for any failing test using the EECS dataset. We recommend using this information to replicate the autograder tests locally and debug from there.

**Note**

- If the front end doesn’t supply a year, default values of `startYear = 1900` and `endYear = 2020` are provided by `NGordnetQueryHandler.readQueryMap`.
- If `k = 0`, or the user does not enter `k` (which results in a default value of zero), then the `startYear` and `endYear` should be totally ignored.
- If a word never occurs in the time frame specified, i.e. the count is zero, it should not be returned. In other words, if `k > 0`, we should not show any words that do not appear in the `ngrams` dataset.
- If there are no words that have non-zero counts, you should return an empty list, i.e. `[]`.
- If there are fewer than `k` words with non-zero counts, return only those words. For example if you enter the word “potato” and enter “k = 15”, but only 7 hyponyms of potato have non-zero counts, you’d return only 7 words.

## Task 1: Nonzero k

> Modify your `HyponymsHandler` and the rest of your implementation to deal with the `k != 0` case.

This task will be a little trickier since you’ll need to figure out how to pass information around such that the `HyponymsHandler` knows how to access a “useful” `NGramMap`.

In addition, we recommend handling the `k != 0` case separately from the `k == 0 case`, as your implementation will be building off of what you’ve already done in Project 4C.

This means your code should still be able to handle the `k == 0` case.

For testing the `k != 0` case, see the [Testing](https://sp26.datastructur.es/proj4/proj4-testing/#project-4d-wordnet-k0) spec for more information.

> **TimeSeries**
>
> You might have noticed we didn’t provide a `TimeSeries` class. Remember that a `TimeSeries` extends the `TreeMap` class, meaning if you want to use any of its equivalent methods, you can substitute `TimeSeries` objects with `TreeMap` objects and call the respective `TreeMap` method (e.g. instead of `data()` you would use `values()`).
>
> **NGramMap**
>
> Do not make a static NGramMap for this task! It might be tempting to simply make some sort of `public static NGramMap` that can be accessed from anywhere in your code. This is called a "global variable". We strongly discourage this way of thinking about programming, and instead suggest that you should be passing an NGramMap to either constructors or methods. We’ll come back to talking about this during the software engineering lectures.

## Task 2: Autograder Buddy

> Copy in the `AutograderBuddy` implementation you used to complete Project 4C. Modify it to also use `wordHistoryFile` and `yearHistoryFile`.

## Submission

Try submitting to the autograder. You may or may not pass everything.

- If you fail a correctness test, this means that there is a case that your local tests did not cover.
- The autograder will not run unless you fix all your style errors. Reminder that you can check style in IntelliJ as often as you’d like: ![Run style checker in IntelliJ](https://sp26.datastructur.es/assets/resources/style-guide-img/intellij_style_checker.webp)
- You will have a token limit of **4** tokens every 24 hours. We will not reinstate tokens for failing to add/commit/push your code, run style, etc.

Project 4D will be worth 160 points.

Grading breakdown:

- **HyponymHandler k == 0 Single Word (25%)**
- **HyponymHandler k == 0 Multi Word (25%)**
- **HyponymHandler k != 0 Single Word (25%)**
- **HyponymHandler k != 0 Multi Word (25%)**

The score you receive on Gradescope is your final score for this assignment (assuming you followed the [collaboration policy](https://sp26.datastructur.es/policies/#collaboration-policy)).

> **Platform supplement** (for learners outside Berkeley): Submission and the autograder are only available to currently enrolled Berkeley students. If you are not at Berkeley, you can complete this part as follows: finish the code as usual, write your own tests for the `k != 0` case (e.g. `tests/TestKNonzeroHyponyms.java`) modeled on `TestOneWordK0Hyponyms` and `TestMultiWordK0Hyponyms`, and verify locally; when all tests pass and the style checker reports no errors, this phase counts as complete. Ignore the token limit on submissions.

## Front End

### Setup

The remainder of this assignment is optional, but strongly recommended.

This portion of the project combines the powers of `NGramMap` (Project 4A) and `WordNet` (Project 4B, 4C, and 4D). To get started, copy `TimeSeries`, `NGramMap`, `HistoryHandler` and `HistoryTextHandler` from Project 4A into Project 4D. You should also adjust `Main.java` so that it registers all three handlers.

### Adding New Buttons

Getting a list of hyponyms is cool, but what can sometimes be even cooler is plotting their relative frequencies. For example, if the user enters the words “food, cake”, startYear = 1900, endYear = 2020, k = 8 and clicks “Hypohist”, they’d be able to see the relative frequency of the 8 most popular words which were hyponyms of food and cake over the time period between 1900 and 2020.

In this part, you’ll edit three different types of files:

- HTML
- JavaScript
- Java

We assume that you have NO prior familiarity with HTML or JavaScript. It is very common in real-world projects to have to modify code with which you are not familiar, even possibly in programming languages you have never seen.

### Adding the Hypohist Buttons

Open the `ngordnet.html` file. Locate the code that creates the existing buttons, e.g. `History` and `Hyponyms`. Using your intuition, copy and paste the pieces of code that you think are necessary to create two new buttons that say “Hypohist” and “Hypohist (text)”.

When you’re done, try clicking the Hypohist button, and nothing will happen.

### Creating a Hypohist Handler

Back in `Ngordnet.main.Main`, register a new Handler called `HypohistHandler`. It should be registered to the String `hypohist`. This handler should simply return the text “hello i am hypohist”. Run your Java server, and it is now ready to listen for Hypohist clicks.

With your server running, try clicking the Hypohist button, and … still nothing will happen!

### JavaScript Callbacks

Even though our server is listening for Hypohist clicks, and we are clicking the Hypohist button, nothing is happening!

That is, your browser isn’t even trying to send the query over to your Java file. This is because HTML code is generally dumb, i.e. basically doesn’t do anything but specify what the website should look like.

The language typically used to describe how a page works is called JavaScript. Despite the name, it has literally nothing to do with Java, and is widely believed to have been a marketing ploy (see [this page](https://www.webucator.com/article/why-javascript-is-called-javascript/) or [this video by JavaScript’s creator Brendan Eich](https://www.youtube.com/watch?v=XOmhtfTrRxc&t=125s)) in the mid-1990s when Java was new and cool, and JavaScript was just coming into existence.

Let’s peer inside the dark universe of front-end JavaScript programming. Open “ngordnet.js”. This is the code that acts as the middleman between the beautiful (?) visual user interface in the browser and your Java code. Note that the HTML and Javascript files for this project are not up to professional standards, and I honestly hacked them together pretty quickly, keeping them as simple as possible so you would feel at least slightly comfortable playing around with them.

Your difficult task: Try modifying the Javascript code so that when you click the “Hypohist” button, you successfully get back the text outputted by your `HypohistHandler`, which should be “hello i am hypohist” if you used my exact suggestion above. We suggest not using LLMs for this task, and instead try to figure it out by pure intuition.

The very old-school word for this process of just fumbling your way through a quick and dirty programming job is “hacking”, though the word has many competing meanings these days.

Tips:

- Pattern match carefully!
- Feel free to edit, test, and experiment. You’re not going to break anything permanently.
- Use git checkout to get the original version of the JS file if you break something.
- Don’t cheat by just asking an LLM what to do. This skill of editing and experimenting with code you don’t understand
is important when prototyping and hacking together code.
- In the real world, production code should never ship what was created via this hacking process. However, it can be
very useful for prototyping!

### Hypohist

Next, fill out the handler for the Hypohist button so that it behaves as expected, that is, this button should return a plot of the relative frequency of the words returned by Hyponyms over the period stated.

That is, we’ll do what we said above: For example, if the user enters the words `"food, cake"`, sets `startYear=1900`, `endYear=2020`, and `k=8`, and clicks the “Hypohist” button, they’d be able to see the relative frequency of the 8 most popular words which were hyponyms of food and cake over the time period between 1900 and 2020.

Note: Behavior is pretty straightforward if k > 0 for Hypohist. If k = 0, it’s not clear what should happen. Maybe come up with a cool idea.

If you’d like to go above and beyond in this project, read through the [Optional Features](https://sp26.datastructur.es/proj4/proj4-bonus-features/) spec!

The WordNet part of this assignment is loosely adapted from Alina Ene and Kevin Wayne’s [Wordnet assignment](http://www.cs.princeton.edu/courses/archive/fall14/cos226/assignments/wordnet.html) at Princeton University.
