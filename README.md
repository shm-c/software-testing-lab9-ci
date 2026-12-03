# Software testing course: CI experiment

Unit suites: lab1, lab3, lab4. API suite: lab5 on localhost:5050. UI suite: lab8 on localhost:8010, nightly/manual.

The initial version retains two observed specification defects so a failing CI run can be recorded. Follow-up commits fix the service return type and HALF_UP amount rule without weakening tests.

Sources: course-provided teaching modules and specifications; original lab1-lab8 workspace is unchanged. See pyramid.md and .github/workflows/test.yml.

CI reproduction: this branch starts with the original contract failures; the next commit fixes only implementation code.
