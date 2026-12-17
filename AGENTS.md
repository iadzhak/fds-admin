## File editing constraints

Use `apply_patch` for all local file edits. Never create, edit or delete files
via shell write tricks: no `cat >`, no heredoc, no `sed -i`, no `> file`,
and do not use Python scripts with read_text/write_text to modify files.
Formatting commands and bulk mechanical rewrites are the only exception.
