# Changelog

What changed in each release of FairShare.

## v1.1 (2 December 2026)

### Fixed
- February in century years like 2100 now has 28 days. Before, any year divisible by 4 was treated as a leap year. (#7)

### Added
- Both versions ask before deleting a purchase, and say which one is about to go. (#8)
- Screenshot of the window version and a sample text menu session in the README. (#10)

### Changed
- The .gitignore now uses GitHub's Python template, plus rules that keep real household data out of the repo. (#9)

## v1.0 (2 December 2026)

First finished version.

- Text menu and window versions, sharing the same core in `fairshare.py`
- Housemates with move-in and move-out dates
- Purchases split equally or by agreed amounts
- Regular bills added a month at a time and split by days lived
- Search, and spending by category
- Settle up with as few payments as possible, and export the plan as CSV
- Saving to a plain text file, skipping damaged lines safely
- The window asks to save before closing, and Ctrl+S saves (#3)
- README (#1) and automated tests (#2)
