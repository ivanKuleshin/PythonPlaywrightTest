# Test design techniques (black-box)

A reference, not a procedure. Use your own judgment to choose the techniques that fit the user's request
and the feature; there is no required set.

| Technique                | Useful when                                  | Idea                                                          |
|--------------------------|----------------------------------------------|---------------------------------------------------------------|
| Equivalence partitioning | There are inputs                             | Group values treated alike; one test per group                |
| Boundary value analysis  | There is a range, length, count or date      | Test each limit and its neighbours                            |
| State transition         | There are modes, statuses or sessions        | Cover transitions between states, valid and invalid           |
| Use case (scenario)      | A user goal spans several steps              | Main success path, then the ways it can fail                  |
| Decision table           | The result depends on combined rules         | One case per distinct rule                                    |
| Pairwise                 | There are three or more independent options  | Cover pairs of values instead of every combination            |
| CRUD                     | The feature manages records                  | Create, read, update, delete, then act on a deleted record    |
| Error guessing           | Experience suggests where it may break       | See [`common-problems.md`](common-problems.md)                |
