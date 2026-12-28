# Agent Notes for the Resume Repo

## Cover letters

Each role keeps its cover letter template at `by-role/<role>/cover-letter.md`.
The template is John's letter, with `{tags}` marking the parts that change
per application.

John writes each letter by hand, in conversation with an agent, not with a
script. He supplies the job listing and the role's template. Draft the letter
from them, and John decides what it says.

To turn a finished letter into a PDF, run Pandoc directly. You don't need a
build file or a script. Use the same filter and options as the resume PDF, so
the letter matches the resume:

~~~sh
pandoc letter.md -o letter.pdf --lua-filter tools/row-rules.lua --pdf-engine=xelatex \
  -V "mainfont=DejaVu Sans" -V geometry:margin=0.75in -V fontsize=10pt
~~~
