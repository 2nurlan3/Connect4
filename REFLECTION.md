# Reflection: Refactoring Connect 4 to PEP 8

## What Changed
- Replaced single-letter and abbreviated names (`b`, `col`, `p`, `r`, `c`) with descriptive names (`board`, `column`, `player`, `row_index`, `col_idx`).
- Standardized indentation to 4 spaces and added proper spacing around operators and commas.
- Split long line-based win checks into reusable directional checks (`check_direction_win`) so lines stay under 79 characters.
- Extracted input validation into `prompt_column()` and added module and function docstrings.

## What I Learned
- Clean formatting and smaller functions make game logic easier to read and debug without changing how the game behaves.
- Running a linter before and after refactoring gives clear, objective feedback on style improvements.
