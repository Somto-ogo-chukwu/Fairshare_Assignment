# FairShare

FairShare keeps track of shared costs in a student house. It's built around Vanessa's house, where Vanessa, Dara and Nsugbe split the rent, the bills and the food shop.

Each time someone pays for something, you log who paid and who it was for. FairShare keeps a running balance for everyone, and when it's time to sort it out, it works out who pays who with as few payments as possible.

There are two versions that share the same core:

- a text menu you use in the terminal
- a window version with buttons and lists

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

The first time you open either version, it loads an example house so there's something to look at. In the text menu, type a number and press Enter. Press Enter on its own to accept the answer in [brackets]. In the window, fill in the boxes and click the buttons. Save before you close, or your changes are lost.
