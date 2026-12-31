# The book standard

Owner's decision, 31 December 2026: **a learner with only the book must be able to master the whole course**, from absolute beginner to advanced, without a tutor, a video or the internet at their side. Tutors teach from the same book. A lesson that only says what to do is not finished.

This holds for **every learning resource of every course**: books, tasks, projects, project kits, setup lessons, slides, explainers and tutor guides. No short versions.

Model chapter: `content/linux-administration/w01-the-system`.

## Every lesson

| Part | What it must do |
|---|---|
| Ticket | a real problem of a real person at KFL, and what will exist at the end |
| Before you begin | what is needed, how long, where to stop. The first lesson of a course explains how to read the book |
| Concept | the ideas in plain words, with a comparison from daily life, before the first technical word is used. Each new word is explained when it first appears |
| Watch it done | one complete example with the thinking said aloud |
| Lab | every step printed in full: the command or code to type, the result to expect, and what it means. Never "explore", "set up" or "configure" without the exact steps |
| Practice rounds | at least two for each lesson, right after the part they practise, with full answers |
| More than one way | the same job done in two or more ways, and a table that says when to use which |
| Break it and repair it | a planned mistake, its exact error, the repair |
| Project | something finished and useful, built in small steps that each run, then tested with a good and a bad case |
| Common mistakes | what you see, why, what to do |
| Go deeper | for those who want the reason behind the reason |
| Check yourself | questions with answers and the part to repeat |
| Your variation | easy, medium, hard; a hint for each |
| Quick reference | one table to keep |
| Workplace note | why this matters at work |

## Every module and course

- Help fades: first every step is shown, then built together, then built alone from a description and a checklist. A full solution stands at the end.
- Each module ends with a finished project that uses all its lessons. Each course has several complete projects, and a final one that is planned, built, tested, documented and defended.
- Later projects use the tools from earlier ones.
- Design, writing and business courses follow the same rules: the exact menu, value, key or sentence for each step, the picture or text to expect, the same result by two routes, and finished pieces. Every click counts as a command.

## Truth

- **Nothing in a book is invented.** Commands and programs are run and their real output is printed. For Linux lessons, `tools/fill_console.py` does it on a clean machine (`tools/lab_vm.sh`: a complete virtual computer that can also be restarted). Named programs are also run by `tools/test_labs.py`.
- Say where a learner's result will differ from the book.
- Files are introduced with ``Save this as `NAME`:`` so that the tools find them.
- After a rewrite, sign-off goes back to `pending`. The owner signs.

## Checking

Add `book: complete` to the front matter of a lesson when it meets this standard. `python3 tools/book_check.py` then fails if a part is missing, and shows how far each course has come.
