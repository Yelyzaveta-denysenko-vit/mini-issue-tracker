# Mini Issue Tracker — Figma Design implementation brief v1.0

Source of requirements: S1 (SD_Spec, Release MVP US-01…US-08). UX decisions: D-01…D-10 (Decision Log). Use only this file.

## 1. Purpose and scope
Low-fidelity, editable desktop wireframes for an internal issue tracker used by 3 team members: Agent A and Agent B (Team Member), Lead (Team Lead). Release MVP only: create issues, view list and details, assign, set priority, change status, comment, view Important issues.

## 2. Design constraints
- Desktop frames 1440×900, grayscale, low-fidelity (D-01).
- Figma-native editable layers; meaningful layer names; one working page.
- Local reusable components: Button, Text Field, Text Area, Select, Badge (Status / Priority), Issue Row, Tab, Comment Item. Auto Layout where practical.
- All review annotations go in a separate Section named "Review notes" outside product frames.
- No page icons, square icon placeholders, decorative boxes, row-selection checkboxes or bulk controls.

## 3. Canonical screens and states (exact IDs)
| ID | Frame |
|---|---|
| S-01 | Authentication boundary: app name "Mini Issue Tracker", text "Authentication entry — mechanism TBD", button "Continue". No password field (D-02). |
| S-02-A | Issues List, tab "All" active |
| S-02-B | Issues List, tab "Important" active |
| S-02-C | Issues List, empty: "No issues yet" |
| M-01 | Create Issue modal over S-02-A: default state |
| M-01-V | Create Issue modal: validation state |
| S-03 | Issue Details |
| REF-01 | State reference (in Review notes) |

## 4. Required labels and data
- List columns: ID · Title · Status · Priority · Assignee. Missing priority = "Not Set"; missing assignee = "—". Title on one line, full title only in S-03.
- List header: tabs "All" / "Important", button "New Issue".
- M-01 fields: "Title *", "Description *"; buttons "Create", "Cancel". No inputs for ID, status, priority, author or date.
- M-01-V messages: "Title is required" under Title, "Description is required" under Description.
- S-03 fields: ID, Title, Description, Status, Priority, Assignee ("Unassigned" if none), Author, Created at. Link "← Back to list".
- S-03 controls: Assignee select + "Apply"; Priority select + "Apply"; Status select + "Apply"; comment text area + "Add comment"; comments list (author, date-time, text; empty: "No comments yet").

## 5. Controls and permissions
| Action | Team Member, not assignee | Team Member, assignee | Team Lead, not assignee | Team Lead, assignee |
|---|---|---|---|---|
| View, create, comment | enabled | enabled | enabled | enabled |
| Assign / reassign | disabled | disabled | enabled | enabled |
| Change priority | disabled | disabled | enabled | enabled |
| Change status | disabled | allowed transitions only | disabled | allowed transitions only |
Disabled controls stay visible with a hint: "Only Team Lead can assign", "Only Team Lead can set priority", "Only the assignee can change status", "Closed issue has no further transitions" (D-05). Assignee options: Agent A, Agent B, Lead. Priority options: Low, Normal, High, Critical ("Not Set" is never an option, D-03). Changes are confirmed with "Apply" and the user stays on S-03 (D-06). Comments are allowed on Closed issues (D-09).

## 6. Status transitions
Statuses: Open, In Progress, Resolved, Closed. Allowed only: Open → In Progress; In Progress → Resolved; Resolved → Closed; Resolved → In Progress. Closed has no outgoing transitions. The Status select lists only allowed next statuses.

## 7. Important Issues rule
Important = priority is High or Critical AND status is not Closed. Resolved issues stay Important. "Not Set" is not Important. The Important tab shows the same columns as All.

## 8. Required empty / error examples
"No issues yet" (S-02-C); "No important open issues" (empty Important tab, can be a small state example); "No comments yet"; "Comment cannot be empty"; "Comment was not saved. Try again." with the typed text kept in the field (D-10).

## 9. Navigation intent (annotations only, no prototype now)
S-01 → S-02-A; tabs switch S-02-A ↔ S-02-B; "New Issue" → M-01; "Create" → S-02-A with the new row; "Cancel" → previous list; row → S-03; "← Back to list" → the tab the user came from (D-07).

## 10. Sample data
| ID | Title | Status | Priority | Assignee |
|---|---|---|---|---|
| 1 | Login fails after password reset | Open | High | Agent A |
| 2 | Payment page timeout | In Progress | Critical | Agent B |
| 3 | Broken link in footer | Resolved | High | Agent B |
| 4 | Crash on export to CSV | Closed | Critical | Agent A |
| 5 | Typo on settings page | Open | Normal | — |
| 6 | Slow search on large projects | Open | Not Set | — |
Important tab shows issues 1, 2, 3. S-03 example: issue 3, Author Agent A, Created at 2026-12-01 10:15, two comments.

## 11. State reference (REF-01, compact)
- Status control examples for all 4 statuses (Open, In Progress, Resolved, Closed) with their allowed targets.
- S-03 control panel in 4 user contexts: Team Member not assignee; Team Member assignee; Team Lead not assignee; Team Lead assignee.
- Do not create full-screen copies for every role × status combination.

## 12. Exclusions
Password/SSO forms, search, filters other than All/Important, sorting, bulk actions, issue deletion, change history, attachments (deferred), AI recommendations (future), dashboards, mobile layouts, backend or permission logic in code, prototype interactions.

## 13. Acceptance checklist
- [ ] Frames S-01, S-02-A, S-02-B, S-02-C, M-01, M-01-V, S-03 exist with exact IDs.
- [ ] Exactly four statuses; transitions match section 6.
- [ ] Important tab contains issues 1, 2, 3 only.
- [ ] Permissions match section 5 in all 4 contexts; Team Lead not assignee cannot change status.
- [ ] Create has only Title and Description.
- [ ] Empty and error states from section 8 present.
- [ ] Annotations are outside product frames; layers are editable and named.
