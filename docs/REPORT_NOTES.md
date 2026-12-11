# Assignment 3 Report Notes — CareerWay

The PDF report is included in the submission archive. This Markdown note tracks the same SRS traceability.

- **FR-01:** JWT login/registration and candidate vs reviewer route permissions.
- **FR-02:** Candidate profile editing and skills, education, location, GitHub portfolio.
- **FR-03:** Query-backed job filtering and manual job-description intake.
- **FR-04:** Deterministic skill overlap score, matched and missing tags.
- **FR-05:** Matching bounties recommended from missing skill tags.
- **FR-06:** 48-hour, user-specific claim expiration checked on submission.
- **FR-07:** GitHub repository/PR URL submissions and notes.
- **FR-08:** Reviewer queue, 1–5 rubric, approval or changes requested.
- **FR-09:** Approved submissions yield badge skill tags and points.
- **FR-10:** Public leaderboard from verified points.
- **FR-11:** PDF with saved candidate facts and links to approved GitHub proof. No fabricated experience.
- **FR-12:** Persistent application stages as Kanban columns; select menus replace drag and drop.
- **FR-13:** Saved resume-generation history linked to job IDs.
- **FR-14:** 36 sample job rows, 12 demo bounties, optional test users.

**Deviations:** Vanilla JavaScript and SQLite replace proposed React and MySQL for offline demo simplicity; job listing templates are fictional seed examples; skill matching is transparent keyword overlap rather than model-based AI. Advanced recruiter job publishing, provider API refresh, scraping, background expiry workers, untrusted code execution and real-time collaboration are future work.

**Collaboration evidence:** Assignment 3 asks for meaningful separate Git commits and screenshot proof. Do not invent them. The project coordinator should ask each group member to contribute real code/review commits on feature branches and capture the actual GitHub contributors/commit screen before final LMS submission.