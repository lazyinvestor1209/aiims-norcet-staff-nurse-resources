# Question timing template

For each newly reviewed question, record a suggested active solving time. Include reading, working and checking. Exclude reading the explanation. Use a second reviewer and try the question under the intended exam conditions.

| Field | Example |
| --- | --- |
| Stable question ID from the reader | norcet-mains-new-year-2027-special-q004 |
| Type | Numerical |
| Difficulty in the original question | Difficult |
| Target seconds | 120 |
| Reason | Read the values, set up the formula, calculate and check units |

Add a row to the shared `targets` map in `website/result-share.js`. Use the reader's globally unique question ID, never its shuffled ordinal. For Nursing chapter banks use the full bank path followed by `#` and the item ID to prevent collisions. Keep the reviewed source, answer key, stored attempts and exam deadlines unchanged.

```js
['unique-question-id', {seconds: 75, type: 'Numerical'}],
```

Use a positive whole number of seconds and one of `Concept`, `Numerical` or `Case study`. Check that the total fits each timed section, including enough time for any items without an authored target. The current target applies when opening earlier attempts too.

Questions without an override use an estimate. Easy, medium and difficult items use weights of 0.7, 1 and 1.3. Calculation and long-reading items receive multipliers of 1.4 and 1.2. Each timed window distributes its remaining seconds proportionally, rounded to whole seconds. Untimed practice uses a 60-second reference. These are practice estimates, never official time limits.

Run `node website/timing.test.cjs` and inspect the answer review on a phone and desktop. Check that a skipped question without a recorded visit shows no elapsed time and that the target stays the same after switching languages.
