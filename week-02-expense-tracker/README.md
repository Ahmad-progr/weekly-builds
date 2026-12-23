# Week 2: Expense tracker in Java

I never know where my money goes in a month, so this week's build is a small command-line expense tracker. You add what you spend, it saves everything to a CSV file, and it adds it up by category, for all time or for one month.

Written in Java, using what we cover in Programming Fundamentals: classes, `ArrayList`, a `Scanner` menu, and reading and writing files. The tests run with plain `javac` and `java`, so there's nothing to download.

## How to run it

You need Java 17 or newer.

```bash
cd week-02-expense-tracker
javac -d out src/*.java
java -cp out Main example_expenses.csv
```

Leave out the file name and it uses `expenses.csv`, which it creates the first time you add something.

```
1. Add an expense
2. List expenses
3. Totals by category
4. Delete an expense
5. Quit
Choose: 3
Month (YYYY-MM, blank for all time):
Books          Rs    1000.00
Food           Rs    1250.00
Mobile         Rs     500.00
Transport      Rs     550.00
Total          Rs    3300.00
```

Every add and delete is saved straight away, so closing the terminal doesn't lose anything.

## The CSV file

```
date,category,amount,note
2026-12-01,Food,450.00,Lunch at the cafeteria
2026-12-02,Transport,300.00,Bus to campus for the week
```

You can open it in Excel or Google Sheets, or edit it by hand. Categories don't care about capital letters, so `food` and `Food` count as one. Commas aren't allowed in a category or note, because they would break the columns.

## Tests

```bash
javac -d out src/*.java test/*.java
java -cp out ExpenseTrackerTest
```

```
PASS  adds up the total
PASS  totals by category
...
10 passed, 0 failed
```

I wrote a tiny test runner instead of using JUnit, so the tests need no build tool. Each test is a method, and a failed check throws an error that the runner counts.

## How it works

- `Expense` holds one item: date, category, amount and note. Its constructor rejects a missing category or an amount of 0 or less, and it turns itself into a CSV line and back.
- `ExpenseTracker` keeps an `ArrayList<Expense>`, saves it to the file and loads it back. `totalsByCategory` goes through the list and adds each amount to its category in a `TreeMap`, which keeps the categories in alphabetical order.
- `Main` is the menu. It reads your choice with a `Scanner`, catches bad input like a wrong date or a word where a number should be, and asks again.
