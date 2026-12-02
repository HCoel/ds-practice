| date | task | what went wrong | pyramid layer that should catch it | check added |
| --- | --- | --- | --- | --- |
| 2026-12-02 | 6 | no test stopped peeks from using fresh users (cumsum could be removed) | 3| tests (def test_peeks_reuse_the_same_users())|