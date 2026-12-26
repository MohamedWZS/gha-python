I suggest we treat this as a small **real-world CI/CD project**, where you're responsible for implementing the GitHub Actions workflows as a DevOps engineer.

We'll keep the Python application relatively simple so that most of your effort goes into GitHub Actions.

# 1. The project

## Python Expense Report Generator

Imagine you're working for a company that receives CSV files containing employee expenses. The company has a Python application that validates these files and generates financial summary reports.

For example, the application receives a CSV file containing:

```csv
employee,category,amount
Mohamed,Travel,500
Ahmed,Food,100
Sara,Travel,300
Ahmed,Equipment,200
```

And generates a JSON report:

```json
{
  "total_expenses": 1100,
  "expenses_by_category": {
    "Travel": 800,
    "Food": 100,
    "Equipment": 200
  }
}
```

The application should also reject invalid data, such as:

- Negative expenses.
- Missing employee names.
- Invalid amounts.
- Missing required columns.

This gives us a practical application with meaningful tests, dependencies, potential failures and downloadable outputs.

### Technology stack

| Tool | Purpose |
|---|---|
| Python | Application |
| uv | Dependency management |
| pytest | Unit testing |
| Ruff | Linting and formatting checks |
| GitHub Actions | CI/CD automation |
| GitHub Artifacts | Storing generated reports and test results |

# 2. What we're going to automate

Imagine your team has the following requirements.

### Requirement 1 — Validate every pull request

Whenever a developer opens or updates a pull request targeting `master`:

- Check code formatting.
- Check for linting errors.
- Run automated tests.
- Verify that the application can generate a report.
- Prevent merging if required checks fail, using branch protection where available.

### Requirement 2 — Test against multiple Python versions

The application must support Python 3.11, 3.12 and 3.13.

Every pull request should be tested against all three versions.

### Requirement 3 — Handle failures

Whenever tests fail:

- Upload the test results for investigation.
- Skip subsequent jobs that depend on successful tests.
- Display a failure summary.

### Requirement 4 — Generate reports automatically

Whenever code is pushed to `master`:

- Validate the code.
- Run tests.
- Generate an expense report.
- Upload the generated report as a downloadable artifact.

### Requirement 5 — Allow manual execution

An employee should be able to manually trigger the report generation workflow and select which sample dataset to process.

For example:

- January expenses.
- February expenses.
- March expenses.

### Requirement 6 — Optimize workflow execution

Avoid unnecessary work by:

- Caching dependencies.
- Running independent jobs in parallel.
- Skipping workflows for documentation-only changes where appropriate.
- Cancelling outdated workflow runs on the same pull request.

# 3. Workflow architecture

We will have two main workflow files.

## Workflow 1 — Continuous Integration (`ci.yml`)

Triggered by pull requests and pushes to `master`.

```mermaid
flowchart TD
    A[Push / Pull Request] --> B[Lint and Formatting]
    A --> C[Test Python 3.11]
    A --> D[Test Python 3.12]
    A --> E[Test Python 3.13]

    C --> F{Tests passed?}
    D --> F
    E --> F

    F -->|Yes| G[Integration Check]
    F -->|No| H[Upload Failure Reports]

    B --> I[Workflow Summary]
    G --> I
    H --> I

    style B fill:#2563eb,color:#fff
    style C fill:#2563eb,color:#fff
    style D fill:#2563eb,color:#fff
    style E fill:#2563eb,color:#fff
    style G fill:#16a34a,color:#fff
    style H fill:#dc2626,color:#fff
    style I fill:#9333ea,color:#fff
```

## Workflow 2 — Report Generation (`generate-report.yml`)

Triggered manually or after successful CI on `master`.

```mermaid
flowchart TD
    A[Manual Trigger] --> C[Select Dataset]
    B[Successful CI on master] --> D[Default Dataset]
    C --> E[Setup Python and uv]
    D --> E
    E --> F[Install Dependencies]
    F --> G[Generate Report]
    G --> H{Successful?}
    H -->|Yes| I[Upload JSON Artifact]
    H -->|No| J[Publish Error Summary]

    style I fill:#16a34a,color:#fff
    style J fill:#dc2626,color:#fff
```

We'll decide how to connect these two workflows when we reach that stage.

# 4. GitHub Actions concepts you'll practice

These are the concepts I'd prioritize from the material you've studied so far.

| Concept | How we'll use it | Priority |
|---|---|---|
| Workflows, jobs and steps | Entire automation process | Essential |
| Events and triggers | Push, PR and manual execution | Essential |
| Event filters | Branches and file paths | Essential |
| GitHub contexts | Access branch, actor and event information | Essential |
| Expressions | Evaluate workflow conditions | Essential |
| Third-party actions | Checkout and setup uv | Essential |
| Environment variables | Configure report paths and filenames | Essential |
| Job dependencies (`needs`) | Control execution order | Essential |
| Artifacts | Store reports and test results | Essential |
| Dependency caching | Reduce installation time | Essential |
| Conditional execution (`if`) | Control steps and jobs | Essential |
| `failure()`, `success()`, `always()` | Handle different execution outcomes | Essential |
| Matrix strategy | Test multiple Python versions | High |
| Step and job outputs | Pass information between jobs | High |
| Manual inputs | Select expense datasets | High |
| `continue-on-error` | Experiment with optional checks | Medium |
| Reusable workflows | Reuse automation logic where useful | Medium |
| Secrets | Authenticate an external integration if we add one | Optional |

We'll introduce secrets when we have a genuine reason to use them.

# 5. Expected repository structure

By the end of the project, your repository should look approximately like this:

```text
gha-python/
│
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── generate-report.yml
│
├── src/
│   └── expense_report/
│       ├── __init__.py
│       ├── main.py
│       ├── validator.py
│       └── report.py
│
├── tests/
│   ├── test_validator.py
│   └── test_report.py
│
├── data/
│   ├── january.csv
│   ├── february.csv
│   └── march.csv
│
├── .gitignore
├── .python-version
├── pyproject.toml
├── uv.lock
└── README.md
```

# 6. Our implementation roadmap

We'll build this incrementally, as you would when introducing CI into an existing project.

| Phase | Task | Difficulty |
|---|---|---|
| 1 | Prepare the Python application and unit tests | 🟢 Easy |
| 2 | Create a basic CI workflow | 🟢 Easy |
| 3 | Introduce linting and parallel jobs | 🟢 Easy |
| 4 | Configure pull requests and event filters | 🟢 Easy |
| 5 | Introduce dependency caching and artifacts | 🟡 Medium |
| 6 | Handle failures and conditional execution | 🟡 Medium |
| 7 | Implement matrix testing | 🟡 Medium |
| 8 | Implement manual report generation | 🟡 Medium |
| 9 | Connect workflows and pass outputs | 🟠 Intermediate |
| 10 | Optimize and review the entire pipeline | 🟠 Intermediate |

Throughout these phases, I'll introduce intentional problems for you to troubleshoot.

For example:

- A workflow succeeds even though a test failed.
- An artifact isn't uploaded when tests fail.
- A job gets skipped unexpectedly.
- A dependency cache never gets a hit.
- Tests pass locally but fail on the GitHub runner.
- One Python version fails while the others succeed.

# 7. How I suggest we work together

Since your objective is learning, I'll act as your mentor and code reviewer.

**My responsibilities**

- Provide the Python application code so you can focus on GitHub Actions.
- Give you requirements for each phase.
- Explain unfamiliar concepts.
- Help you navigate official documentation.
- Review your workflows.
- Give you debugging hints before revealing solutions.
- Explain production practices and their trade-offs.

**Your responsibilities**

- Write the GitHub Actions workflows yourself.
- Research actions and their available inputs.
- Commit and push your changes.
- Investigate workflow logs.
- Explain your implementation decisions.
- Fix issues with guidance.

I'll provide complete workflow solutions when you explicitly ask for them.

---

## Where we'll start

**Phase 1 — Prepare the application.**

We'll use your existing `gha-python` repository, your `uv` setup and your `master` branch.

Before writing any workflows, we'll make sure the following commands work locally:

```bash
uv sync --locked
```

```bash
uv run ruff check .
```

```bash
uv run ruff format --check .
```

```bash
uv run pytest -v
```

```bash
uv run python -m expense_report.main --input data/january.csv
```

Once these work, you'll have an actual application to automate.

Later, as you progress through the remaining course sections, we can extend this same project with Docker, deployment environments, cloud storage and AWS integration. For now, the scope is **continuous integration, workflow control and automated report generation**.
