# Decision Log — T038-PS-067

This log records the principal implementation decisions identifiable in the
submitted source code. It describes the current implementation, not proposed
future features.

| ID | Decision | Rationale / consequence |
|---|---|---|
| D-01 | Use Python and the standard library for the application. | Keeps execution lightweight and avoids external runtime dependencies; CSV, dataclasses, date handling and CLI support are provided by Python. |
| D-02 | Use CSV files as the input and output interchange format. | Makes the datasets inspectable and editable with common spreadsheet tools. `DataLoader` builds in-memory indexes for efficient lookups. |
| D-03 | Separate loading, validation, scheduling, allocation, commands and reporting into modules. | Keeps responsibilities isolated and makes individual components easier to test and maintain. |
| D-04 | Order courses by descending enrolment, then descending credits, then course code. | Prioritizes high-impact courses while retaining deterministic tie-breaking. |
| D-05 | Assign courses to the earliest feasible exam session. | Produces a simple, repeatable timetable while checking student constraints and physical hall packing. |
| D-06 | Treat student clashes and capacity/compatibility failures as hard constraints; allow a recorded core-course-gap fallback. | Prevents silent violation of hard rules while making the documented soft fallback visible in violation reports. |
| D-07 | Use largest-first hall packing and permit at most two compatible courses per hall. | Uses hall capacity while applying duration, department, column-capacity and special-needs restrictions. |
| D-08 | Interleave two courses using alternate columns and prioritize special-needs students for the first row of ground-floor halls. | Reduces adjacent seating of students from the same course and supports the seating accommodation implemented by the seating engine. |
| D-09 | Reserve chief invigilators before assigning ordinary invigilators. | Gives chief coverage priority and accounts for availability, department conflicts and workload limits. |
| D-10 | Rebuild only sessions affected by supported change commands. | Preserves unaffected hall and roster rows and limits recalculation after postponements, hall closures or late registrations. |
| D-11 | Export both CSV and human-readable text reports. | Supports downstream processing as well as manual inspection of timetables, seating, invigilation and violations. |
| D-12 | Keep the project as a command-line backend without a database or graphical interface. | Matches the submitted implementation scope; inputs and outputs remain file-based. |

## Known scope boundaries

- The scheduler uses a deterministic heuristic; it is not a global optimization solver.
- The implementation reports unplaced courses and staffing shortages rather than bypassing constraints.
- The README identifies optional stretch goals that are not implemented as supported commands.
- The included tests exercise representative core behaviors; they are not a substitute for the official evaluation dataset or exhaustive business-rule testing.
