# Charts

Lets agents answer with charts, tables and buttons. You sort a table with a click, and a button sends your answer.

<img src="window.webp" width="760" alt="The answer to a question about the orders of a week: a chart with two bars for each day, and two buttons below it, Find out why and Compare the month.">

It comes with [furb](https://github.com/uael/furb) and is on at a first start. `/kits` turns it off.

Just ask, such as `Show the failed tests of each day as a chart` or `Give me three names to choose from, as buttons`.

| In an answer | What you can do |
| --- | --- |
| a table | click the head of a column to sort by it. A second click turns the order around, a third one brings back the first order |
| a table to choose from | click a row to answer with it |
| buttons | click one to send the words behind it as your message |
| a curve | point at it to see the label and the number at that spot |
| a drawing that is wider than the page | click `more columns` to move it |

## What the agent writes

It's Markdown, so an answer can still be read where nothing draws it:

````markdown
```chart
Failed tests
Monday | 41
Tuesday | 17
```

```buttons
Fix them now
Leave them | Leave them as they are
```
````

## Limits

- A chart draws a bar for each number. With more than 16 rows of one number each, it draws a curve instead.
- A chart with no numbers in it is shown as plain text.
