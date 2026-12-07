# AI prompts used
Grouped by topic. The work ran over two Claude Code sessions: session 1 covered the bug fix, the backend and a first page; session 2 covered the rest.

## Understanding the task
1. (Pasted the Beep invitation email) What are they expecting?
2. C:\Users\SaiKrishna\Downloads\job-feed-starter — check this code.
3. Explain this code in simple terms: how it is set up (files, functions, data flow) and what is broken.

## Backend: bug fix, search and API
4. Now that the bugs are clear, fix them (the wrong year number in "0-2 yrs", and the case-sensitive city and duplicate cleaning), then test the whole application for other issues of the same kind. The brief also has a second task (one track) — what does it need?
5. Check the city data is right: every spelling ("bangalore", "PUNE") should land in the correct city, with no data lost.
6. "bangalore" has 27 raw posts but I see 5. Walk me through where the rest go.
7. Instead of relying only on an alias list, match cities by similarity, with a 60% threshold.
8. Add the same case-insensitive, 60% city matching to the backend, with tests (Bengaluru/bangalore, Delhi/New Delhi).
9. Time and space complexity matter: make it scale to a much larger dataset.
10. Re-check ISSUE.md against the code, prove the filter-order fix (164 -> 176 jobs), and explain how "0-2 yrs" passes the fresher filter.
11. Same company, title and city but different experience: I think that's a different post. What would changing the rule do? (Kept the specified rule for the hidden tests and recorded the idea in NOTES.md.)

## Frontend: the mobile-first page
12. The frontend track expects a UI as well, right? I'd like to cover it too.
13. Go ahead and build the mobile-first page.
14. (Shared the handoff note from session 1) Continue from here: test the web page first.
15. Add city and experience filters: one filter icon next to search that opens a panel, options built from the data (not hard-coded), and a second tap unselects.
16. "Fresher" and "Freshers welcome" mean the same. Group experience values with regex, keep them data-driven, and order them low to high (0-1, 0-2, 1-3).
17. Always sort newest first, support multi-word search ("hyderabad analyst"), and add a newest/oldest toggle.
18. Polish the filter panel: smooth open, close and Clear, and close it automatically when the user scrolls.
19. Apply links fail to load. Show the job details on a separate page, with a back button that returns to the same place in the list.

## Wrap-up
20. Write a handoff note so another Claude session can continue this work in a separate folder.
21. Update NOTES.md to cover both the backend and UI work, and explain its "Unsure" and "Threw away" lines.
22. How many lines of the original code changed, and can we reduce the code without changing behaviour?
