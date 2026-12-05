# Week 7 - Bugs found by checking and testing

## Bug 1
- **Found by:** Ruff
- **Where:** lab1/lint_practice.py, average_score
- **What the specification says should happen:** The function should return the average of a list of scores, or `0` if the list is empty.
- **What actually happened:** A spelling mistake (`totl` instead of `total`) caused an error every time the function ran, and a backup rule in the code hid the error and gave `0` every time.
- **How I fixed it:** Fixed the spelling from `totl` to `total`, removed the error-hiding code, and added a simple check to return `0` when the list is empty.
- **The test or rule that now catches it:** Running ruff check, which flags misspelled variable names like totl


## Bug 2
- **Found by:** pytest 
- **Where:** validators.py, is_valid_title
- **What the specification says should happen:** Titles up to 200 characters are allowed, including a title of exactly 200 characters.
- **What actually happened:** A 200-character title was rejected because the code used `< MAX_TITLE_LENGTH` instead of `<= MAX_TITLE_LENGTH`.
- **How I fixed it:** Changed `<` to `<=` on the return line so 200 characters is accepted.
- **The test or rule that now catches it:** `test_200_character_title_is_valid` in `test_from_spec.py`
