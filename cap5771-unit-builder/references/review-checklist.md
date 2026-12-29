# Review checklist for course notes (automated review)

Use this list to review the course notes of one unit of CAP5771 "Introduction to Data Mining". The notes replace the textbook for students: a student learns the unit from them alone, often at night, with no one to ask. Read as that student and as the teacher of the course.

The kinds below come from the author's reviews of earlier units. They are where problems were found, not a limit: report any other problem that you find.

## Kinds of problem

1. **Unclear reference.** "That section", "it", "this", "the table above", "the previous step": the reader cannot tell what it refers to without searching. Name it, or link to it.
2. **A mention without a link.** A mention of another module, unit, section, dataset, interactive or Python page that has no link. The link uses Hugo `ref` (relative), never a full address. The link is as specific as possible (author, 2026-12-27): the section of the module or unit, the step of the interactive with its options, the question, the card topic, or the figure of the explainer (`#s3`), not the top of a page. A link that could be more specific is a finding too.
3. **A number or a result without its derivation.** A value that a student cannot recompute from what the notes give: a probability, a mean, a standard deviation, an error, a gain. Propose the derivation, in a closed block `{{< answer "Derivation" >}}…{{< /answer >}}`. Compute every number that you propose with a script (Python), and give the script's output.
4. **An imprecise or wrong statement.** A definition or a claim that is too loose, too strong, or false: a wrong inequality (> where ≥ is right), a rule with exceptions not stated, a word used in two meanings. Check disputed points against the textbook text.
5. **Missing explanation.** A step that is stated but not explained; an idea that a student would ask "why?" about; a claim with no example; a story or an example whose point is not stated.
6. **A question that does not stand alone.** A "Check yourself" question, or an item, that needs an earlier question, a table or a step to be understood.
7. **A topic that no unit teaches.** A method or idea named in passing that the course does not teach, without saying so.
8. **Existing material not linked.** The unit's interactive, explainer or Python page already shows what a passage describes (a step, a plot, a dataset), but the notes do not link to it. An interactive keeps its state in the address: `{{< interactive "<name>" "mode=explore&step=<step>&<option>=<value>" >}}text{{< /interactive >}}`.
9. **A dataset that is hard to follow.** What a unit adds to a dataset of an earlier unit is not clear, or the text tells the history of the dataset instead of the data as it is now.
10. **Notation, formatting and display.** Notation that is not defined, a table that is hard to read, a header that does not say what a column holds, numbers in different formats, a formula that is too long for a phone screen.
11. **Practice.** A section with no "Check yourself" list, or a list with no link to further practice in the unit's interactive or Python page.
12. **"Take it further".** An item that is not outside the objectives of the unit, an item taught in a later unit with no link to it, an item that the Python page already does.
13. **Plain technical English.** A sentence too long to follow, passive voice that hides who acts, a word that changes for one idea.
14. **Other.** Any problem that fits no other kind.

15. **"Why?" at every rule.** For each rule, step or choice the notes state, ask: would a student ask "why?", and do the notes answer it? The author asks this more than any other question, and the automated reviewers of the trial found it least often.
16. **Correct but imprecise.** A statement that is true but loose: a word that admits two readings, a rule stated without its condition, a quantity without its unit, an "always" or "never" that is not proved. Check each technical term against its definition in the vocabulary and the textbook.
17. **A weak example.** An example that does not show the point it is there for, an invented case that a student would find unrealistic, or a story whose lesson is not stated.
18. **A term used before it is defined,** or defined in another unit without a link.
19. **Grammar.** Agreement, articles, tense, punctuation, a missing or repeated word, a sentence with no verb, a pronoun with the wrong number. Use US spelling. A sentence that is correct but hard to read is kind 13.
20. **Equation syntax and symbols** (author, 2026-12-28).
    - **A variable typed as plain text.** Every variable in the text and in the tables is math: `\( k \)`, not `k`, also with a value: `\( k = 3 \)`, not `k = 3` or `**k = 3**`. This holds for Greek letters too. Plain text shows the letter in roman type, and the same variable then has two forms on one page. To find the candidates, run `python3 ~/.claude/skills/cap5771-unit-builder/scripts/plain_symbols.py <notes.md>`, and judge each one: a point named A, a class named "o", the key N and a unit (5 K, 22 g) are not variables. The script does not list a capital letter that stands alone, so look for those when you read.
    - **Exception: a variable of Python code** (author, 2026-12-28). A name that refers to the code is code, not math: in backquotes in the text and in tables (`k`, `n_init`, `k = 3`), and as `\texttt{…}` inside a formula (`\( \texttt{k} = 3 \)`). Decide by what the sentence refers to: "the number of neighbors \( k \)" is the quantity, "set `k` in the first cell" is the code. A code name typed as plain text, or set as an ordinary math variable, is a finding too.
    - **Headings.** No heading of the notes has math today, and a heading gives its anchor to the links. Do not propose math in a heading, or in a link text that quotes one. If a unit has such headings, ask the author once, with one item of `action: "question"`.
    - **LaTeX.** Delimiters that do not match, `*` or `x` for `\times`, a hyphen for a minus sign, a word or a function name set as a product of letters (use `\text{…}`, `\max`, `\log`), a multi-letter subscript without `\text{…}`.
    - **Symbols.** One symbol for one quantity in the whole unit, defined at its first use. A vector is bold everywhere or nowhere. An index is defined.
    - **Punctuation.** A display formula that ends a sentence ends with a period; the displays of one unit follow one rule.

## The link inventory

Do this for kinds 2 and 8. Reading for problems is not enough: the neural networks notes had a full review, and the next round still found 35 missing links and 14 explainer figures that were not cited (2026-12-28).

1. **List the targets.** The headings of this unit's notes and of the other units' notes, the steps, options and card topics of each interactive of the unit, the figures of each explainer, the cards of the Python page, and the tables of the Data page.
2. **List the mentions.** Go through the notes from the first line to the last. Record each mention of a module, unit, section, dataset, figure, plot, interactive step or question, with its line and one mark: linked to the most specific target, linked to a general target, or not linked.
3. **Go through the targets the other way.** For each step, figure and card that no line links, ask whether a passage describes what it shows.
4. **Write one item** for each mention that is not linked or is too general, and for each target of step 3 that fits a passage. Do not propose a link that repeats one in the same paragraph.
5. **Open each proposed link** in a browser and read what it shows. An address can answer with status 200 and show the wrong step, or a page that has been taken down.
6. **Report the counts:** mentions, linked, general, not linked.

## Decisions already made

Do not propose against the author's standing decisions: `references/notes-review.md`, section "Decisions that carry over to every review", and the notes rules in `references/unit-files.md`.

## Examples from the author's reviews

Each example shows one problem of a kind, found by the author in a reviewed unit (`[M2U1]` data types, `[M2U2]` preprocessing, `[M3U1]` decision trees). They show what each kind means; they are not a list of passages to look for. The kinds 15 to 20 have no section here: the examples of 15 to 18 are in the sections "5. Missing explanation", "4. Imprecise or wrong statement" and "14. Other kinds", and kinds 19 and 20 give theirs in the list above.

## 1. Unclear reference

- **[M2U1]** Text: "This is simple, but it loses the other values of C6. If many data objects have a missing value, it loses much of the dataset." Problem: "it" has no clear subject; the reader cannot tell what loses the values. Fix: "the other values of C6 are lost too … much of the dataset is lost."
- **[M2U1]** Text: "To use them on another form, extract features." Problem: the reader cannot tell which forms "another form" means; they were listed earlier and are not named here. Fix: "To use them on graph data or ordered data, extract features: …"
- **[M2U2]** Text: "It is in the next section." Problem: the reader cannot tell what "it" is, or which section comes next. Fix: "Keeping a subset of the old attributes, without making new ones, is feature selection. The section [Feature selection](#feature-selection) describes it."
- **[M2U2]** Text: "splits can fall inside a group". Problem: "group" was never defined in this place; the reader cannot tell whether it means a class, a stratum or a cluster. Fix: "a split point can separate close values", with a link to the test of the methods.
- **[M3U1]** Text: "That section shows both sets in full." Problem: the reader cannot tell which section; it was named two lines and a list earlier. Fix: name and link it: "The section [What a tree can and cannot express](#…) shows both sets in full."
- **[M3U1]** Text: "It does not change when a split makes the children purer." Problem: "it" has no clear subject, and the claim has no example. Fix: name the classification error, and show the loyalty card: 5 customers wrong before and after the split, error 0.417, while the Gini index falls from 0.486 to 0.472.

## 2. A mention without a link

- **[M2U1]** Text: "The page on anomaly detection, under Resources, says more." Problem: the reader must search for the page, and "under Resources" points to an old location. Fix: "The supplement on [anomaly detection]({{< ref "/supplements/anomaly-detection" >}}) says more."
- **[M2U1]** Text: "The goal, objectives and vocabulary of this unit are on the unit page." Problem: three named panels, and no link to any of them. Fix: link each word to its panel: `[goal](…#goal)`, `[objectives](…#objectives)`, `[vocabulary](…#vocabulary)`.
- **[M2U2]** Text: "The first unit of this module showed this for age and income." Problem: a reader who wants to review the earlier example cannot reach it. Fix: link the words to the exact section: `[The first unit of this module]({{< ref "…/notes" >}}#standardize-first)`.
- **[M2U2]** Text: "ChiMerge" and "the scikit-learn user guide", in "Take it further". Problem: the reader is sent to outside sources with no way to find them. Fix: link Kerber's ChiMerge paper and the scikit-learn page "Decomposing signals in components", after checking that each address works.
- **[M3U1]** Text: "more likely to overfit (unit 2 of this module)." Problem: the notes name unit 2 seven times and never link it. Fix: link each mention to the matching section of the unit 2 notes, for example "Overfitting and underfitting".
- **[M3U1]** Text: "Ensembles of trees … Module 5 covers them." Problem: the reader is told the topic is taught later but cannot reach it. Fix: "They are taught in Module 5, unit [Ensembles and imbalanced classes]({{< ref "…/notes" >}})."

## 3. A number or a result without its derivation

- **[M2U1]** Text: "the correlation of C2 with C7 is 1". Problem: the facts C7 = 2 × C2 and C4 = C2 + 10 are given, but not connected to the rule for a correlation of 1. Fix: "Each is an exact straight-line function of C2 with a positive slope, so the correlation is 1."
- **[M2U1]** Text: distances between C1, C3 and C4 after standardization. Problem: the reader cannot recompute the distances, because the standardized values are not shown. Fix: add a table of age, income and their standardized values for C1, C3 and C4, then state the differences that give 1.46 and 3.04.
- **[M2U2]** Text: "the probability is 0.4032 without replacement, and 0.4488 with replacement". Problem: the student cannot see where the two numbers come from. Fix: a closed "Derivation" block: \( \binom{21}{6}/\binom{24}{6} = 54{,}264/134{,}596 \), the same product draw by draw, and \( 0.875^6 \).
- **[M2U2]** Text: the formula for the probability \( P \) that a sample contains all 10 clusters. Problem: the formula is given with no reasoning, so a student cannot check it. Fix: a closed block: one cluster missing has probability \( 0.9^n \), then inclusion and exclusion, with the first terms for \( n = 20 \).
- **[M2U2]** Text: "\( 0.817 (A - 20.29) + 0.576 (B - 19.23) \)". Problem: the reader cannot tell how the eigenvector becomes this formula. Fix: a closed block: the value is the dot product of the centered point with \( \mathbf{v}_1 \), with day 04-11 worked out to −0.44.
- **[M3U1]** Text: "Why is the classification error of a two-class node never more than 0.5?" Problem: the bound is stated, not derived, and \( \max_i p_i \) is easy to misread as 1. Fix: a closed block: the fractions sum to 1, so \( \max_i p_i \ge 1/c \), and the error is at most \( 1 - 1/c \); the root gives 5/12.
- **[M3U1]** Text: "Combine the leaves that the object reaches, by weight." Problem: the result is given, but not the sum that makes it, so the use of 5/12 and 7/12 is unclear. Fix: show \( P(\text{yes}) = 0.417 \times 0 + 0.583 \times 1 = 0.583 \).

## 4. An imprecise or wrong statement

- **[M2U1]** Text: "These properties are independent of the four types." Problem: too strong; a continuous nominal attribute hardly exists. Fix: "In principle, these properties can combine with any of the four types. In practice, nominal and ordinal attributes are discrete …; counts are discrete and ratio."
- **[M2U1]** Text: "This section describes four common faults". Problem: the section describes six (four, then "two more"), so the count is false. Fix: "six common kinds of fault", and "Two more kinds of fault occur often:".
- **[M2U1]** Text: "the daily sales of the store. Values close in time are often similar." Problem: the example does not support the claim; daily sales follow a weekly cycle. Fix: use daily high temperature, where tomorrow is usually close to today.
- **[M2U2]** Text: "a 0 says only 'not this value'". Problem: true for association analysis but read as general; in a distance or a neural network the 0s have an effect. Fix: state that the claim is for association analysis, and say what the 0s do in a distance and in a neural network.
- **[M2U2]** Text: "A good method gives one with high probability." Problem: "high" is vague; the reader cannot tell who sets it. Fix: "gives one with a probability that you choose, such as 0.95. How high it must be depends on the cost of a sample that is not representative."
- **[M2U2]** Text: the error is not used "because entropy also works for more than two classes". Problem: the reason is false; the error also works for any number of classes. Fix: give the real reason with numbers: a split that makes a pure child leaves the error at 5/12, while entropy falls from 0.9799 to 0.8333.
- **[M3U1]** Text: "When the value to predict is a number, … the task is regression." Problem: a number can be a class label, such as a handwritten digit. Fix: "When the value to predict is a quantity, … the task is regression. A number can still be a class label when it only names a category."
- **[M3U1]** Text: "Δ = I(parent) − I(children)", with a request to add "> 0". Problem: the gain can be exactly 0, so "> 0" is wrong. Fix: write "≥ 0", and give an example of gain 0: the checkerboard split \( x \le 5 \).

## 5. Missing explanation

- **[M2U1]** Text: "Two attributes can use the same set of values. Zip code and age are both written as integers." Problem: the reader asks "so what?"; the point is not stated. Fix: "Two attributes can be written the same way and still allow different operations": the mean age means something, the mean zip code does not.
- **[M2U1]** Text: "Interval | \( x' = ax + b \), with \( a > 0 \)". Problem: the reader asks why only this transformation is allowed. Fix: one sentence: it is the only change that keeps equal differences equal; a rise of 10 °C is 18 °F at any temperature.
- **[M2U1]** Text: the textbook story of a file of patients with five fields. Problem: the story names faults in fields that do not explain the result, and does not say its point. Fix: state the point (you cannot see these faults in the numbers), and list each field with its fault.
- **[M2U2]** Text: "K-means did best by this test." Problem: the reader does not know what the test is or how it ranks methods. Fix: describe it: data with known groups, as many intervals as groups, count data objects that share an interval with another group; fewer is better.
- **[M2U2]** Text: the log transformation makes the difference "153 times" become "less than 3 times". Problem: results without the divisions, and no reason why the log changes the comparison. Fix: show 270.00/1.76 = 153 and 0.359/0.131 = 2.74, and explain that a difference of logs is the log of a ratio.
- **[M2U2]** Text: "repeat the step on one of the intervals". Problem: the worked example stops after one split, so the step has no example. Fix: work the second split: choose the interval with the higher entropy, show its split point, and the entropy of three intervals, 0.5747.
- **[M3U1]** Text: "Missing values in the training set" paragraph. Problem: two steps are described but the example shows only the first, so the reader cannot follow the method. Fix: number the two steps and work them on C12 with its income missing.
- **[M3U1]** Text: "the Gini index and entropy can still tell them apart". Problem: "several splits" has no example, so the reader cannot see the claim. Fix: show two splits with the same error, 0.333, and Gini 0.370 against 0.419.
- **[M3U1]** Text: answer "Six of its seven customers returned. A leaf gets the majority class." Problem: the answer skips a step; the reader does not see how it answers "why labeled yes". Fix: "A leaf predicts the majority class. The right child holds 6 yes and 1 no, so it predicts yes."

## 6. A question that does not stand alone

- **[M2U1]** Text: "Why is Euclidean distance a poor choice for the second question in that list, two series of daily temperatures?" Problem: "that list" points to a list in the text, and the reader takes it for question 1. Fix: restate the case in the question: two series with the same shape, one always 10 °C warmer.
- **[M2U1]** Text: "Why does the formula for an ordinal attribute divide by \( n - 1 \)?" Problem: the question does not say what \( n \) is. Fix: "An ordinal attribute has \( n \) values, mapped to \( 0, 1, \dots, n-1 \). Why does its dissimilarity divide \( \lvert x - y \rvert \) by \( n - 1 \)?"

## 7. A topic that no unit teaches

- **[M2U1]** Text: mutual information, named in "Take it further". Problem: the reader expects that a later unit teaches it; no unit does. Fix: keep it in "Take it further", and check every such item against the other units before you say that a later unit covers it.
- **[M2U2]** Text: an answer that says to use "the fraction of the larger class". Problem: the measure appears only in this answer; the notes never define it. Fix: name it as the classification error, give its definition, and link to the Module 3 section that compares the measures.
- **[M2U2]** Text: "Add one attribute at a time while the accuracy improves." Problem: the reader meets the search with no name and asks whether "greedy" is another method. Fix: name it "forward selection", say that it is a greedy search, and name its mirror, backward elimination.
- **[M3U1]** Text: "Later modules show others: a set of rules, a table of probabilities, or a vector of numbers." Problem: no unit teaches rule-based classifiers, so "later modules show" is false for one item. Fix: list only what Module 5 teaches, with links, and drop the rules.

## 8. Existing material not linked

- **[M3U1]** Text: "The tree below was grown from the twelve customers." Problem: the interactive already grows this tree one split at a time, but the notes do not link it. Fix: add `{{< interactive "tree_splits" "mode=explore&ds=grocery&step=grow&m=gini&d=9" >}}Grow step{{< /interactive >}}`.
- **[M3U1]** Text: "Early termination stops a node before …". Problem: the interactive (depth limit 2) and a Try-it card already show this tree, but the paragraph does not link them. Fix: link the Grow step with `d=2`, and the Python page card `#early-stop`.
- **[M3U1]** Text: "Missing values in a new object. Three methods are common:". Problem: the Classify step already shows the customer with no income, with two of the methods. Fix: link `{{< interactive "tree_splits" "mode=explore&ds=grocery&step=cls&x=miss&mv=prob" >}}Classify step{{< /interactive >}}`.

## 9. A dataset that is hard to follow

- **[M3U1]** Text: "Zip code for C9 to C12. Module 2 gave a zip code only to C1 to C8." Problem: the text tells the history of the data, so the reader wonders why some customers lack a zip code. Fix: say only what this unit adds (loyalty card, zip code), and that every row has every value.
- **[M3U1]** Text: the class label "Returned in March" in the notes, and "Returned" in the panel table. Problem: two names for one label, and no reason for "in March". Fix: say once why the month is there (attributes recorded before March), and note under a narrow table that "Returned" is short for it.

## 10. Notation, formatting and display

- **[M2U1]** Text: "**Age, C1 and C3:** \( d = … \)" Problem: in the browser the space after the colon is lost, so the label runs into the formula. Fix: find the cause (a CSS rule of the theme), fix it once for all pages, and search all notes for the same pattern.
- **[M2U1]** Text: the answer uses "5 → 4 and 1 → 0" for the ratings of C2 and C6. Problem: the reader cannot tell where 4 and 0 come from; the mapping was stated elsewhere. Fix: use the ratings 5 and 1, and say once that subtracting 1 does not change \( \lvert x - y \rvert \).
- **[M2U2]** Text: "\( (-\infty, 122{,}000] \), \( (122{,}000, 216{,}000] \)". Problem: the comma of the thousands looks like the comma between the two ends of the interval. Fix: write the ends in thousands of dollars: \( (-\infty, 122] \), \( (122, 216] \), \( (216, +\infty) \).
- **[M2U2]** Text: a table column headed "Direction (A, B)". Problem: the reader cannot tell whether the numbers are temperatures or coefficients. Fix: header "Eigenvector: weight of A, weight of B", and a sentence: "They are the weights of A and B in the new attribute. They have no unit."
- **[M3U1]** Text: "(7, 5): label yes" under the header "Leaves: (yes, no)". Problem: "label yes" is not explained, and the header names only the counts. Fix: "(7, 5) → yes" with header "Leaves: (yes, no) → predicted class", and one sentence that reads an entry aloud.
- **[M3U1]** Text: "The function \( (A \wedge B) \vee (C \wedge D) \) of four binary attributes". Problem: the symbols are not defined. Fix: add 'read "(A and B) or (C and D)" (\( \wedge \) means "and", \( \vee \) means "or")'.

## 11. Practice

- **[M2U1]** Text: each "Check yourself" list ends with its answers. Problem: a student who wants more questions on the topic has nowhere to go. Fix: after the last question, add "More practice: …" with a link to the flash cards of that topic, for example `nearest.html#mode=cards&group=faults`.
- **[M2U2]** Text: "Check yourself" of the section on dimensionality. Problem: the Python page section "The curse of dimensionality" is the practice for it, but the list does not point to it. Fix: add a "More practice" line that links that section of the Python page.
- **[M3U1]** Text: the "More practice" line of "The whole tree, and when to stop". Problem: it links the Python page but not the section that grows this tree. Fix: add "the Python page, section [Grow a tree with scikit-learn]({{< ref "…/python" >}}#grow-a-tree-with-scikit-learn)".

## 12. "Take it further"

- **[M2U2]** Text: "Take it further" item "The curse of dimensionality in Python". Problem: it is not outside the objectives, and the Python page already does it. Fix: remove the item, and link the Python page section from the section's "More practice" line.
- **[M3U1]** Text: "Take it further" item "Grow a tree in Python." Problem: the Python page already grows this tree with `DecisionTreeClassifier`, so the item repeats it. Fix: remove the item, and link the Python page section from the "More practice" line.
- **[M3U1]** Text: "These topics are outside the objectives of this unit", then "Ensembles of trees". Problem: the reader cannot tell if "outside" means this unit or the course; ensembles are taught in Module 5. Fix: add "Some are taught in a later unit; the item says where", and link the unit.

## 13. Plain technical English

- **[M2U1]** Text: "the five ratings map to 0 to 4". Problem: "to … to …" is hard to parse. Fix: "subtract 1 to map the ratings 1 to 5 to the values 0 to 4".
- **[M2U1]** Text: "If many data objects have a missing value, it loses much of the dataset." Problem: the active voice forces a vague "it"; the actor does not matter here. Fix: use the passive: "much of the dataset is lost". The passive is correct when the actor does not matter.
- **[M2U2]** Text: "the methods of one field often help little in another", after "domain" two lines earlier. Problem: two words for one idea; the reader wonders if "field" means something else. Fix: use one term: "the methods of one application domain, such as image processing, often help little in another."
- **[M2U2]** Text: "Each step of this unit gives something and costs something". Problem: vague words for a simple idea. Fix: "Each step of this unit has a benefit and a cost:", with the column headings "Benefit" and "Cost".
- **[M2U2]** Text: "Entropy measures how mixed the classes in an interval are … it is largest, 1, when …". Problem: wordy phrasing. Fix: "Entropy measures class mixture within an interval … The maximum, 1, occurs when the two classes occur equally often."
- **[M3U1]** Text: "Any value between the smallest and the largest value is possible, but only the points between neighboring values of the training data give different splits." Problem: one long sentence with two ideas; the second half is unclear. Fix: split it, with an example gap (48,000 to 52,000) and the count, 11 candidates.

## 14. Other kinds

- **[M2U1]** Text: "the mean income of zip codes" as the example of spatial autocorrelation. Problem: a weak example; the reader does not see the effect at once. Fix: use a clearer, familiar case: rainfall at weather stations a few miles apart.
- **[M2U2]** Text: monthly z-scores remove the season from daily temperatures. Problem: a reader thinks of an obvious alternative (a moving window) and the notes do not say how it compares. Fix: compute it, add a column, and state the difference: the moving window also hides a warm spell of weeks.
- **[M2U2]** Text: PCA by the eigenvectors of the covariance matrix. Problem: the reader knows the SVD and the notes do not connect the two. Fix: a closed block that computes the SVD of the centered data and shows that \( V \) holds the eigenvectors and \( \sigma_i^2/7 \) the eigenvalues.
- **[M3U1]** Text: "Probabilistic split." Problem: the text lets the reader build a wrong model: a random choice of branch from class probabilities. Fix: state what is unknown (the attribute value, not the class), and "The object is not sent down one branch at random: it goes down every branch at once."
