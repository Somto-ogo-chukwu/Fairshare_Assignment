# FairShare

FairShare keeps track of shared costs in a student house. It's built around Vanessa's house, where Vanessa, Dara and Nsugbe split the rent, the bills and the food shop.

Each time someone pays for something, you log who paid and who it was for. FairShare keeps a running balance for everyone, and when it's time to sort it out, it works out who pays who with as few payments as possible.

There are two versions that share the same core:

- a text menu you use in the terminal
- a window version with buttons and lists

## What it looks like

The window version:

![FairShare window version](docs/window.png)

The text menu, settling up the example house:

```
FairShare for Vanessa's house.

1. People
2. Add a purchase
3. See everything
4. Search purchases
5. Edit or delete a purchase
6. Settle up
7. Record a payment
8. Spending by category
9. Save
10. Add a month of regular bills
11. Change the regular bills
Choose (0 to quit): 6
  Vanessa pays Dara £112.74
  Vanessa pays Nsugbe £101.08
Save this plan as a CSV file? (y/n) [n]: n
Has everyone paid? (y/n) [n]: n
```

## What it can do

- Add housemates, rename them, and record when they move in or out
- Log a purchase, split equally or by amounts you agree
- Keep a list of regular bills (rent, broadband, council tax) and add a whole month of them at once. Anyone who only lived there for part of the month pays for the days they were there.
- Search purchases by words, category, who paid, or dates
- Show spending by category for any month
- Work out who pays who, save that plan as a CSV file, and mark it as paid
- Save everything to a plain text file

## How to run it

You need Python 3.9 or newer. There's nothing else to install, because tkinter (used by the window version) comes with Python.

Download the code with the green **Code** button, then **Download ZIP**, and unzip it. Or clone it:

```
git clone https://github.com/Somto-ogo-chukwu/Fairshare_Assignment.git
cd Fairshare_Assignment
```

### On Windows

1. Install Python from python.org. On the first screen of the installer, tick **Add python.exe to PATH**.
2. Open the project folder, click the address bar, type `cmd` and press Enter.
3. Run one of these:

```
py gui.py
py cli.py
```

If `py` isn't recognised, use `python` instead.

### On Mac or Linux

Open a terminal in the project folder and run one of these:

```
python3 gui.py
python3 cli.py
```

Some Mac Pythons (Homebrew, for example) come without tkinter. If the window version says tkinter is missing, install Python from python.org instead.

### Using it

The first time you open either version, it loads an example house so there's something to look at. In the text menu, type a number and press Enter. Press Enter on its own to accept the answer in [brackets]. In the window, fill in the boxes and click the buttons. Press Ctrl+S (Cmd+S on Mac) to save. If you close the window with unsaved changes, it asks whether to save first. The text menu asks the same thing when you quit.

## Files

| File | What it is |
|---|---|
| `fairshare.py` | The house rules: money, dates, splitting costs, balances, settling up, saving and loading. Both versions use it. |
| `cli.py` | The text menu |
| `gui.py` | The window version |
| `test_fairshare.py` | Tests for both versions |
| `data/sample_ledger.txt` | The example house loaded on first run |

## The data folder

When you save, everything goes into `data/ledger.txt`. Each line is one thing: a housemate, a purchase, a payment or a regular bill, with the parts separated by `|`. For example:

```
expense|1|Big Tesco shop|8640|2026-09-02|Groceries|1|1:2880,2:2880,3:2880
```

Money is stored in whole pennies, so £86.40 is `8640`. That stops rounding errors from creeping in.

If a line gets damaged, FairShare skips it, tells you which line it was, and keeps a copy of the original file as `ledger.txt.broken`.

Your own ledger and payment plans are listed in `.gitignore`, so they never get uploaded.

## Checking it works

```
python3 test_fairshare.py
```

On Windows, use `py test_fairshare.py`.

This builds a made-up house and runs through everything: amounts and dates, splitting costs, moving in and out, regular bills, search, settling up, saving and loading, the text menu, and the window. If anything gives the wrong answer, it stops and shows where. If tkinter isn't installed, the window test is skipped.

At the end it prints a small table comparing the quick way of settling up with a brute-force search that always finds the fewest payments. It shows how often the quick way gets the best answer, and how long the slow way takes as the house gets bigger.

## GenAI acknowledgement

I used generative AI (Claude, made by Anthropic) as a helper on this project, as the module allows for the Git and GitHub work.

What I used it for:

- Talking through how to structure the code and name things clearly
- Suggesting checks for bad input, like amounts, dates and damaged lines in the save file
- Drafting tests and the README
- Setting up the GitHub side: issues, branches, pull requests, the .gitignore and the release

What I did myself:

- Decided what the app should do and how the house rules work, such as splitting bills by days lived
- Read, ran and tested every change before it was merged
- Rewrote anything that didn't make sense to me, so I can explain all of the code
