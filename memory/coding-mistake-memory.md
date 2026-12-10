# Coding tutor mistake memory

Mistakes made by the coding tutor ([role: code.tutor]), so they are not repeated.

## C++ · cite real file line numbers, never snippet-relative ones

- **Mistake:** I numbered lines from a `sed | cat -n` extract of one function and called them "dòng 20", which pointed to a different line in the user's file.
- **Correct:** line numbers in a review must be the file's own (`grep -n`, or `file:line`), or quote the code instead of a number.
- **Caught by:** user.
- **Revisit:** before naming a line, take it from `grep -n` on the file, and quote the code next to it.
