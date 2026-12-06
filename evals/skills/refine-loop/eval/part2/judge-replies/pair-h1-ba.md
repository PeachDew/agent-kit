Two versions of the same passage of technical writing follow. Which one reads better for a technical reader, judged on clarity (the meaning comes across on the first read) and naturalness (it sounds like a careful person wrote it)? Reply with one line: the letter A or B, a dash, and one sentence of reason.

Version A:
The instructions file and each skill are placed as symbolic links into this checkout, so an edit here is live at once (`--copy` writes independent copies instead). The installer never deletes or overwrites: a destination that already exists is skipped and reported, and with `--force` it is moved aside first.

Version B:
Everything is placed as a link into this checkout, so an edit here is live at once. The installer never deletes or overwrites: an existing destination is skipped and reported, and `--force` moves it aside first.

=== REPLY ===
A - It says exactly what gets installed and how (symbolic links to the instructions file and each skill, with `--copy` as the alternative), where B's "Everything" and bare "link" leave the reader guessing.
