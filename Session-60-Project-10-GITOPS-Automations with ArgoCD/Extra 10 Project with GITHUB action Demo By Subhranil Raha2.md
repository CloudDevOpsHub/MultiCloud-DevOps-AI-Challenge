## Session Overview

This was the 10th and penultimate project session of a DevOps cohort (started September 18), focused on **GitHub Actions** as a CI/CD tool. A student presenter, **Subhranil Raha** (1.5 years experience), delivered a full theory-plus-practical session on GitHub Actions using his own project — **PulseBoard**, an uptime monitoring application. The session concluded with a student (**Ravi**) demoing a learning platform application he built independently, followed by career and job-search discussions.

---

## GitHub Actions — Core Concepts Covered

### What GitHub Actions Is

- GitHub's **native automation tool** — workflows, runners, and pipeline definitions live inside the same repository, eliminating the need to integrate external CI servers.
- **No servers to install**; results surface directly in pull requests; thousands of pre-built actions available in the GitHub Marketplace; free for public repositories.
- Market adoption context: **47% of organizations** use GitHub Actions vs. 32% GitLab CI and 28% Jenkins (JetBrains survey); Jenkins remains significant in legacy/enterprise environments.

### Jenkins vs. GitHub Actions Mapping

| Jenkins Concept | GitHub Actions Equivalent |
|-----------------|---------------------------|
| Jenkinsfile     | Workflow (YAML file)      |
| Agent           | Runner                    |
| Plugin / Task   | Action                    |

- Key behavioral difference: **Jenkins stages run sequentially by default**; GitHub Actions **jobs run in parallel** unless `needs:` dependencies are declared.
- Jenkins requires manual plugin management and UI configuration; GitHub Actions is Microsoft-managed, enterprise-grade, and code-first.

### Workflow Anatomy

- Every workflow lives in **`.github/workflows/`** in the repository; GitHub auto-detects and executes files placed there.
- Structure (top to bottom): `name` → `on` (event trigger) → `jobs` → `runs-on` (runner OS) → `steps` (sequential within a job).
- **`uses`** — calls pre-built or custom actions (e.g., `actions/checkout@v4`); accepts `with:` parameters analogous to function arguments.
- **`run`** — executes shell commands; multiple commands use the YAML pipe (`|`) symbol.
- **`with:`** passes parameters to `uses`-based actions (e.g., `node-version: 24` passed to `actions/setup-node`).

### GitHub Actions – Important Keywords

| Keyword | Purpose |
|---|---|
| `name` | Workflow name |
| `on` | When workflow runs |
| `jobs` | Tasks to execute |
| `runs-on` | Runner machine |
| `steps` | Individual commands/actions |

### Event Triggers

- **`push`** — fires on branch push (most common for CI).
- **`pull_request`** — fires when a PR is opened or updated.
- **`workflow_dispatch`** — adds a manual "Run Workflow" button in the GitHub UI.
- **`schedule`** — cron-based for nightly tasks.
- **`workflow_call`** — enables reusable/callable workflows.

### Jobs, Steps, and Parallelism

- Jobs run **simultaneously** unless `needs:` is specified; steps within a job run **sequentially on the same runner machine**.
- Files created in one step are accessible to later steps in the same job, but **not** to other jobs.
- If a dependency job fails, dependent jobs are **skipped** automatically (demonstrated by deliberately breaking backend test).

### Security Best Practice — Pin Actions to Full Commit SHA

- Using `actions/checkout@v7` ties the workflow to a tag that can be **silently updated** by the action author, introducing untested code.
- Recommended production practice: pin to the **full commit SHA** (e.g., `actions/checkout@<full-sha>`) to lock to exactly the tested code version.
- Historical precedent: hackers have exploited tag mutability to inject malicious releases into supply chains.

### Matrix Strategy

- **`matrix:`** allows testing across multiple OS/Python-version combinations in a **single job definition** rather than duplicating jobs.
- Example: `os: [ubuntu-latest, windows-latest]` × `python: [3.11, 3.12]` generates 4 parallel jobs automatically.
- Demonstrated with `workflow_dispatch` trigger — requires manual execution (not auto-triggered on push).

### Dependency Caching

- Declaring `cache-dependency-path: requirements.txt` causes GitHub Actions to cache Python packages between runs, **reducing subsequent run time significantly** (demonstrated: 1 min 12 sec → 23 sec on cache hit).
- Cache is stored and managed entirely by GitHub's infrastructure — no separate infrastructure needed.

### Secrets and Environments

- Sensitive values (e.g., database passwords) stored under **Settings → Secrets & Variables → Actions → Repository Secrets**; referenced in YAML as `${{ secrets.DB_PASSWORD }}`.
- **Environments** (`staging`, `production`) created under Settings → Environments; production environment configured with **Required Reviewers** to enforce manual approval before deployment (continuous delivery gate).

### Artifacts

- When a runner finishes, its filesystem is destroyed; use **artifacts** to persist files (e.g., test coverage reports) across workflow runs.
- Coverage reports downloaded from the artifacts panel show file/function/class-level coverage data.

### Self-Hosted Runners

- Teams can register their own machines as runners and reference them in `runs-on:`.
- **Security warning**: repositories using self-hosted runners should be **private**; public repos with self-hosted runners are vulnerable to arbitrary code execution from forked PRs.

### GitHub Actions Marketplace

- Pre-built actions available from Docker, AWS, Azure, HashiCorp, and GitHub official (e.g., `actions/checkout`, `actions/cache`, `actions/setup-python`).
- Custom actions can be authored, pushed to GitHub, and reused via `uses:` by others or within the same org.

### Reusable Workflows

- A `workflow_call`-triggered YAML file acts as a **callable sub-workflow**, invoked from parent workflows with secrets passed as parameters — used to share staging/production deploy logic without duplication.

---

## PulseBoard Project — Architecture and Pipeline Walkthrough

### Application Architecture

- **Frontend**: React app served by Nginx (two-stage Dockerfile: Node builds, Nginx serves); Nginx reverse-proxies `/api` calls so the browser needs only one address.
- **Backend**: Python + FastAPI; checks monitored URLs every 60 seconds; all config via environment variables; includes Docker health check for Kubernetes readiness.
- **Database**: PostgreSQL; backend waits for DB health before starting; frontend waits for backend.
- **Local run**: single `docker-compose up` command starts all three services; frontend accessible at `localhost:8080`.

### Kubernetes Folder Structure

- `base/` — deployment and service manifests for frontend and backend (always applied).
- `overlays/staging/` and `overlays/production/` — environment-specific overrides using **Kustomize** (no file duplication; DB passwords not stored in repo).

### Terraform Folder

- Defines **two AWS ECR repositories** for storing Docker images; not executed during the session — referenced as homework context.

### CI Pipeline (`ci.yaml`)

- Triggers on `push` to `main`; runs **four parallel jobs**: `backend`, `frontend`, `terraform`, `integration`.
- `integration` job declares `needs: backend` — will be skipped if backend fails.
- Backend job spins up a **Postgres service container** (password: `test`) for integration testing.
- Terraform job runs `validate` and lint — no infrastructure is created; validates syntax before merge.
- On failure, the failed job's status propagates immediately; subsequent dependent jobs are cancelled.

### Docker Build Pipeline (`docker.yaml`)

- Builds **frontend and backend Docker images** and pushes them to **GitHub Container Registry (GHCR)** — GitHub's native image registry, analogous to Docker Hub but co-located with the repo.
- Images tagged `latest` and available for use in subsequent deployment jobs.

### Deploy Pipeline (`deploy.yaml` + `reusable-deploy.yaml`)

- Triggered via `workflow_dispatch`; calls the reusable deploy workflow for both staging and production environments.
- Uses **`actions/setup-kind`** to create a local Kubernetes (Kind) cluster, pulls images from GHCR, and deploys using Kustomize overlays.
- Production deployment **pauses for reviewer approval** due to the Required Reviewers gate on the production environment — reviewer clicks "Review Deployment" and approves to proceed.
- Full flow demonstrated live: staging deployed automatically → production awaited approval → approved → deployed.

### OIDC Homework (Advanced)

- Students were assigned to implement **OpenID Connect (OIDC)** authentication to AWS — allows GitHub Actions to assume an AWS IAM role **without storing long-lived credentials** as secrets.
- Workflow would run `terraform plan` (not apply) against real AWS infrastructure using the OIDC token.

---

## GitOps Concept Introduction

- **GitOps** = everything through code; no UI-driven changes; Git is the **single source of truth** for both application and infrastructure state.
- Intent: a single `git push` to the main branch should propagate all the way to a live deployment with no manual intervention.
- Current pipeline (GitHub Actions) handles CI and image build; **Argo CD** introduced as the missing piece for continuous deployment and visibility into cluster state.
- Tomorrow's session will cover Argo CD, the full GitOps architecture diagram, and two-repository strategy (app repo + config/infra repo).

---

## Jenkins vs. GitHub Actions — When to Use Which

- **Legacy/banking/finance companies**: Jenkins remains dominant due to decade-long investments and on-premise requirements.
- **Modern cloud-native teams**: GitHub Actions preferred — simpler setup, integrated with GitHub, Microsoft-backed enterprise support.
- **Primary CI/CD role or event-driven systems**: GitHub Actions; **10+ years experience profiles**: may still encounter Jenkins heavily.
- Key insight: maintaining the **YAML workflow file** is the core skill — understanding `runs`, `uses`, `steps`, `needs`, secrets, and environments is what separates proficient users from copy-paste users.

---

## Student Project Demo — Ravi's Learning Platform ("DoubtFlow")

Ravi demonstrated an independently built **learning management + Q&A platform** with the following capabilities:

- **Student view**: submit questions tagged by topic (live class, interview, etc.); attach files/images; view personal activity dashboard (questions asked, answered, open).
- **Instructor view**: see all questions assigned to them; claim and answer questions; track question lifecycle (open → in-progress → solution provided).
- **Admin view**: approve/decline user registrations; manage member roles; view platform-wide analytics and question volume by date.
- **ATS integration**: students upload resume + job description; system scores resume against JD and provides match percentage.
- **GitHub activity sync**: student profiles display their GitHub contribution graph.
- **Role hierarchy**: Platform Admin → Organization Admin → Instructor → New Student → Student (each with scoped permissions).
- **Tech stack**: SaaS database + PostgreSQL; built in ~2 weeks; local deployment, with Render targeted for cloud hosting.
- **Domain**: purchased `doubtflow.com` — flagged by Himanshu that an existing "Doubtflow" product may create IP/trademark conflict; Ravi acknowledged and may rename.

Vikas committed to **connecting Ravi with a Dubai-based client** (50+ years experience, active in trading/fintech) for a potential partnership — Ravi to deploy the app to Render and share a live URL by end of day.

---

## Career and Job Search Guidance

### CV and LinkedIn Advice (Himanshu)

- Remove "Open to relocate: Dubai" from an India-targeted CV — it **deters Indian recruiters** from calling.
- "Sponsor required" language should also be omitted; companies assume relocation logistics when they extend an offer.
- Certifications should be moved to **page 1** if space allows; projects are valuable but certifications add credibility weight.
- Vikas offered to connect Himanshu with Dubai-based opportunities; interview typically happens before visa processing, not after.

### Profile Visibility Mechanics

- LinkedIn and job platforms use **algorithmic personalization** — profiles shown to recruiters matching the user's signal profile; GCP-tagged profiles attract GCP roles, AWS-tagged profiles attract AWS roles.
- Clicking too quickly on job posts signals disinterest to platforms, which then **reduces visibility** of that profile for similar roles.

### General Advice

- **Consistency > completeness**: Subhranil's LinkedIn showed 50+ projects all done practically — cited as the benchmark for profile quality.
- Ravi encouraged to **stop self-identifying as a fresher** in interviews; portfolio of 10–12 projects with live demos should do the talking.
- Camera-on discipline in meetings correlates with remote-work trust — Vikas attributed his own remote flexibility to consistent on-camera presence in meetings.
- Students who stayed consistent through the full batch (no dropouts) noted as a cohort-wide achievement.

---

## Action Items

- **All students** — Upload CVs to the shared form for review before next session.
- **All students** — Sync/update LinkedIn profiles as instructed.
- **Ravi** — Deploy DoubtFlow app to Render; share live URL with Vikas by end of day for client introduction.
- **Ravi** — Add fixed dropdowns, teacher leaderboard feature, and clean up UX per Vikas's feedback.
- **Himanshu** — Remove Dubai relocation line and sponsor-required language from CV; move certifications to page 1.
- **All students** — Complete OIDC + Terraform plan homework: implement GitHub Actions workflow that authenticates to AWS via OIDC and runs `terraform plan`.
- **Vikas** — Connect Ravi with Dubai-based fintech client for partnership discussion; facilitate introduction call.
- **Vikas** — Provide written requirements list for DoubtFlow enhancements.

## Next Session

- **Topic**: GitOps deep-dive, Argo CD introduction, full CI/CD architecture diagram, two-repository GitOps strategy, and live deployment to cloud.
- **Time**: 9 AM.
- Final or last session of the batch.


---

# Interview Preparation — GitHub Actions

The answers use the **PulseBoard** pipeline from this session as the example, so you can speak from a real project. Say the first lines of an answer aloud first, then add detail if the interviewer asks for more.

- **Part 1:** 20 interview questions and answers
- **Part 2:** 20 scenario-based questions and answers

> YAML samples use version tags such as `@v7` so they are easy to read. In production, lock the actions as explained in Q14.

---

## Part 1 — 20 Interview Questions and Answers

### Q1. What is GitHub Actions, and what happens when you push code?

GitHub Actions is the automation and CI/CD tool built into GitHub.

1. You push code to the repository.
2. GitHub checks the YAML files in `.github/workflows/` for one that listens to that event.
3. It gives each job a runner, which is a machine that does the work.
4. The runner executes the steps, and the result shows on the commit or pull request.

**In PulseBoard:** a push to `main` starts `ci.yaml`, which tests the backend, builds the frontend and validates Terraform.

### Q2. Explain workflow, job, step, action and runner.

| Term | Simple meaning | PulseBoard example |
|------|----------------|--------------------|
| Workflow | The whole automation, one YAML file | `ci.yaml` |
| Job | A group of steps on one runner | `backend` |
| Step | One task inside a job | Run the tests |
| Action | A ready-made, reusable step | `actions/checkout` |
| Runner | The machine that runs the job | `ubuntu-latest` |

**Easy way to remember:** a workflow has jobs, a job has steps, and a step either uses an action or runs a command.

### Q3. What is the difference between `uses` and `run`?

`uses` calls a ready-made action. `run` executes your own shell commands.

```yaml
steps:
  - uses: actions/checkout@v7
  - uses: actions/setup-python@v7
    with:
      python-version: '3.12'
  - run: |
      pip install -r requirements.txt
      pytest
```

`with:` passes inputs to an action, much like arguments to a function. One step cannot have both `uses` and `run`.

### Q4. How is GitHub Actions different from Jenkins? When would you choose each?

| Point | Jenkins | GitHub Actions |
|-------|---------|----------------|
| Server | You install, patch and back it up | GitHub manages it |
| Pipeline file | `Jenkinsfile` (Groovy) | Workflow (YAML) |
| Default order | Stages run one after another | Jobs run in parallel |
| Extensions | Plugins on the server | Actions called from YAML |

Choose **GitHub Actions** when the code is on GitHub and the team wants less maintenance. Choose **Jenkins** when the company has heavy on-premise needs or many years of existing pipelines.

**Interview tip:** do not say "Jenkins is old". Say the choice depends on where the code lives, the compliance rules and the cost of migration.

### Q5. Which event triggers have you used? How do `push` and `pull_request` differ?

- `push`: runs after commits reach a branch.
- `pull_request`: runs when a PR is opened or updated, so problems are caught before the merge.
- `workflow_dispatch`: adds a manual "Run workflow" button.
- `schedule`: runs on a cron timing, for example a nightly scan.
- `workflow_call`: lets another workflow call this one.

By default, `pull_request` tests the **merge result** of your branch and the target branch, not only your branch.

**Improvement for PulseBoard:** `ci.yaml` runs on push to `main`. Adding `pull_request` would catch a broken test before it reaches `main`.

### Q6. Do jobs run in parallel or in sequence? How do you control the order?

Jobs run in parallel by default. Steps inside a job run in sequence. Use `needs` to make one job wait for another.

```yaml
jobs:
  backend:
    runs-on: ubuntu-latest
    steps:
      - run: echo "backend tests"
  integration:
    needs: backend
    runs-on: ubuntu-latest
    steps:
      - run: echo "integration tests"
```

If `backend` fails, `integration` is **skipped**. For a cleanup or notification job that must run anyway, add `if: ${{ always() }}`.

### Q7. How do you share data between steps and between jobs?

- **Between steps:** they share the same machine, so files are already there. For variables, write to `$GITHUB_ENV` or `$GITHUB_OUTPUT`.
- **Between jobs, small values:** use job `outputs`.
- **Between jobs, files:** use artifacts, because each job gets its own machine.

```yaml
jobs:
  build:
    runs-on: ubuntu-latest
    outputs:
      tag: ${{ steps.meta.outputs.tag }}
    steps:
      - id: meta
        run: echo "tag=${GITHUB_SHA::7}" >> "$GITHUB_OUTPUT"
  deploy:
    needs: build
    runs-on: ubuntu-latest
    steps:
      - env:
          TAG: ${{ needs.build.outputs.tag }}
        run: echo "Deploying $TAG"
```

### Q8. What is the difference between a cache and an artifact?

| | Cache | Artifact |
|---|-------|----------|
| Purpose | Make the next run faster | Keep or share an output |
| Example | pip or npm packages | Coverage report, build file |
| If it is missing | The job still works, only slower | You have lost a result you needed |
| Default lifetime | Removed after 7 days without use | 90 days |

**In PulseBoard:** the pip cache cut a run from 1 min 12 sec to 23 sec, and the coverage report was saved as an artifact.

**Remember:** never keep secrets in a cache, because anyone who can open a pull request may be able to read it.

### Q9. What is a matrix strategy?

A matrix runs one job definition with many combinations of values.

```yaml
jobs:
  test:
    runs-on: ${{ matrix.os }}
    strategy:
      matrix:
        os: [ubuntu-latest, windows-latest]
        python: ['3.11', '3.12']
    steps:
      - uses: actions/checkout@v7
      - uses: actions/setup-python@v7
        with:
          python-version: ${{ matrix.python }}
      - run: python --version
```

This creates 2 × 2 = 4 jobs. Use `exclude` to drop a combination and `max-parallel` to limit how many run together. One matrix can create up to 256 jobs per workflow run.

**Common mistake:** put versions in quotes. Without quotes, YAML reads `3.10` as `3.1`.

### Q10. How do you manage secrets, and how are they different from variables?

**Secrets** are encrypted and masked in logs, so use them for passwords and tokens. **Variables** are plain text, so use them for values such as a region name.

Both can be set at three levels:

- **Organization:** shared by many repositories
- **Repository:** for one repository
- **Environment:** only for jobs that use that environment, such as `production`

If the same name exists at more than one level, the most specific one wins: environment, then repository, then organization.

```yaml
steps:
  - env:
      DB_PASSWORD: ${{ secrets.DB_PASSWORD }}
      AWS_REGION: ${{ vars.AWS_REGION }}
    run: ./deploy.sh
```

### Q11. What is `GITHUB_TOKEN`, and why should you set `permissions`?

`GITHUB_TOKEN` is a temporary token that GitHub creates for each job. It lets the job work with the repository without a personal access token, and it expires when the job finishes.

Give it only the access the job needs:

```yaml
permissions:
  contents: read
  packages: write
```

Here the job can read the code and push images to GHCR, and nothing else. This is **least privilege**: if a step is compromised, the damage is limited. Once you list any permission, the ones you leave out are set to no access (except `metadata`, which stays readable).

### Q12. What are environments, and how does manual approval work?

An environment is a deployment target, such as `staging` or `production`, with its own secrets and protection rules. A job joins it with one line:

```yaml
jobs:
  deploy:
    runs-on: ubuntu-latest
    environment: production
    steps:
      - run: ./deploy.sh
```

With **Required reviewers** on, the job pauses until someone approves. You can add up to six people or teams, and one approval is enough. You can also block people from approving their own deployment and limit which branches may deploy.

**Good point to mention:** the job cannot read the environment's secrets until it is approved.

### Q13. What is OIDC, and why is it better than storing AWS keys?

With OIDC, GitHub proves the workflow's identity to AWS, and AWS returns **temporary** credentials. There is no long-lived access key to store, leak or rotate.

1. The job asks GitHub for a signed identity token.
2. The job sends that token to AWS STS.
3. AWS checks the IAM role's trust policy: is this the right repository, branch or environment?
4. AWS returns short-lived credentials.

```yaml
permissions:
  id-token: write
  contents: read

jobs:
  plan:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: aws-actions/configure-aws-credentials@v6
        with:
          role-to-assume: arn:aws:iam::123456789012:role/github-actions-plan
          aws-region: ap-south-1
      - run: aws sts get-caller-identity
```

Azure and GCP support the same idea through workload identity federation.

### Q14. Why should you pin actions to a full commit SHA?

A tag like `@v7` can be moved to different code. If someone takes over the action's repository, your pipeline runs their code with your secrets. A full commit SHA always points to the same code.

```yaml
- uses: actions/checkout@<full-40-character-sha> # v7
```

**Real incident:** in March 2025, attackers moved the tags of the popular `tj-actions/changed-files` action to malicious code that printed secrets into build logs.

**Newer option:** GitHub now also supports a lockfile, `.github/workflows/actions.lock`. It records the exact commit of every action, including actions used inside other actions. For repositories that adopt it, GitHub says SHA pinning in the workflow file is no longer necessary.

### Q15. What is the difference between a reusable workflow and a composite action?

| | Reusable workflow | Composite action |
|---|-------------------|------------------|
| What it reuses | Whole jobs | A group of steps |
| Where you call it | At job level | At step level |
| Runner | Defines its own | Uses the caller's runner |
| Best for | A standard deploy process | Repeated setup steps |

**In PulseBoard:** `reusable-deploy.yaml` holds the deploy logic once, and `deploy.yaml` calls it for staging and production. Fix it once and both environments get the fix.

### Q16. GitHub-hosted or self-hosted runners: how do you choose?

- **GitHub-hosted:** a fresh machine for every job and no maintenance. This is the best default.
- **Self-hosted:** your own machine. Use it for private network access, special hardware such as GPUs, or strict compliance.

With self-hosted runners, you handle patching, scaling, clean-up and security. Avoid them on public repositories, because a stranger's pull request could run code on your machine.

**At scale:** teams often run them on Kubernetes with Actions Runner Controller (ARC), which can create a runner for a job and remove it afterwards.

### Q17. What are service containers?

They are Docker containers that GitHub starts beside your job, usually for a database or cache needed in tests.

```yaml
jobs:
  backend:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:16
        env:
          POSTGRES_PASSWORD: test
        ports:
          - 5432:5432
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    steps:
      - run: pg_isready -h localhost -p 5432
```

**In PulseBoard:** the backend job tests against a real PostgreSQL instead of a mock. The container is removed when the job ends. The password `test` is fine here because the database is temporary and holds no real data.

### Q18. What does `concurrency` do?

It stops runs in the same group from running at the same time.

```yaml
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
```

- **For CI:** cancel the old run when a newer commit arrives. This saves time and minutes.
- **For deployments:** set `cancel-in-progress: false`, so that a deployment is not stopped halfway.

By default only one run waits in the queue, and a newer run replaces it. Use `queue: max` if every waiting run must go ahead.

### Q19. Explain CI, continuous delivery and continuous deployment using your project.

- **Continuous integration:** every change is built and tested automatically. This is `ci.yaml`.
- **Continuous delivery:** the release is always ready, but a person approves production. This is PulseBoard's approval gate.
- **Continuous deployment:** every change that passes goes to production with no manual approval.

**Short answer for PulseBoard:** "We do continuous delivery. Once started, the deploy workflow releases to staging, then waits for a reviewer before production."

### Q20. What is GitOps, and where does Argo CD fit with GitHub Actions?

GitOps means Git is the single source of truth for both the application and the infrastructure. To change the system, you change Git.

- **GitHub Actions (CI):** tests the code, builds the image, pushes it, and updates the image tag in the config repository.
- **Argo CD (CD):** runs inside the cluster, watches that repository, and makes the cluster match it.

**Main benefits:** the pipeline does not need cluster credentials, manual changes in the cluster show up as drift, and a rollback is a `git revert`.

---

## Part 2 — 20 Scenario-Based Questions and Answers

**How to answer any scenario:** say what you would check first, the likely cause, the fix, and how you would stop it from happening again.

### Scenario 1. The `integration` job shows "Skipped" and nobody changed it. What do you check?

**Likely cause:** `integration` has `needs: backend`, and `backend` failed or was skipped.

**What I would do:**

1. Open the run and look at the workflow graph.
2. Go to the first red job, which is `backend`, and read its failed step.
3. Fix that failure, then use **Re-run failed jobs**.

**Do not** add `if: always()` just to make it run. That would test against a broken backend and hide the real problem.

### Scenario 2. You set up pip caching, but every run still downloads all packages. Why?

**Check first:** the "Set up Python" log. It says whether a cache was found.

**Common causes:**

- `cache: 'pip'` is missing. Caching is off by default, and `cache-dependency-path` only tells it which file to use for the cache key.
- `requirements.txt` changes often, so the key changes each time.
- The cache was made on another feature branch. A run can use caches from its own branch, the PR's base branch and the default branch, but not from a sibling branch.
- The cache was removed after 7 days without use, or because the repository passed its limit (10 GB by default).

```yaml
- uses: actions/setup-python@v7
  with:
    python-version: '3.12'
    cache: 'pip'
    cache-dependency-path: backend/requirements.txt
```

### Scenario 3. Backend tests pass on your laptop but fail in the pipeline with "connection refused" to PostgreSQL.

**What I would check:**

1. **Is the database ready?** Add a health check, so the steps start only after PostgreSQL is healthy.
2. **Is the hostname right?** If the job runs directly on the runner, use `localhost` and map port 5432. If the job itself runs in a container, use the service name, `postgres`.
3. **Are the variables set?** The laptop may have a `.env` file that is not in Git.
4. **Are the versions the same?** Compare the Python and PostgreSQL versions.

**Prevention:** use the same image versions in `docker-compose` and in the pipeline.

### Scenario 4. The production deployment has been "Waiting" for two hours. The manager thinks the pipeline is broken.

**Likely cause:** it is not broken. The `production` environment has required reviewers, and nobody has approved yet.

**What I would do:**

1. Open the run and confirm that it says it is waiting for review.
2. Ask a listed reviewer to click **Review deployments**, then approve.
3. If the only reviewer is away, add a team as the reviewer instead of one person.

**Good to know:** a job can wait up to 30 days for approval.

**Follow-up: "What if it never pauses at all?"** Check that the job has `environment: production` with the exact name. Also check the plan: on Free, Pro and Team plans, required reviewers work only in public repositories.

### Scenario 5. OIDC fails with "Not authorized to perform sts:AssumeRoleWithWebIdentity". How do you debug it?

This means AWS rejected the token, so I compare the token with the role's trust policy.

1. **Workflow:** does it have `permissions: id-token: write`? If this is missing, the job usually fails earlier because it cannot get a token.
2. **AWS:** does the identity provider `token.actions.githubusercontent.com` exist, with audience `sts.amazonaws.com`?
3. **Trust policy:** does the `sub` value match exactly? This is the most common mistake.

| How the job runs | `sub` value |
|------------------|-------------|
| Branch `main` | `repo:my-org/pulseboard:ref:refs/heads/main` |
| Pull request | `repo:my-org/pulseboard:pull_request` |
| Uses an environment | `repo:my-org/pulseboard:environment:production` |

**Two traps:**

- Adding `environment: production` changes the `sub`, so a policy written for the branch stops matching.
- Repositories created after 15 July 2026 use a newer format with ID numbers, such as `repo:my-org@123456/pulseboard@456789:ref:refs/heads/main`. Policies copied from older tutorials will fail. Renaming or transferring a repository also moves it to this format.

**Do not** fix it with `repo:*`. That could let other people's repositories assume your role.

### Scenario 6. The Docker job builds the image but fails with "denied" when pushing to GHCR.

**What I would check:**

1. The job has `packages: write` permission.
2. The login step uses `ghcr.io`, not Docker Hub.
3. The image name is `ghcr.io/<owner>/<image>`, all in lowercase.
4. If the package already exists, this repository has write access in the package settings.

```yaml
permissions:
  contents: read
  packages: write

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: docker/login-action@v4
        with:
          registry: ghcr.io
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - uses: docker/build-push-action@v7
        with:
          context: ./backend
          push: true
          tags: ghcr.io/my-org/pulseboard-backend:${{ github.sha }}
```

### Scenario 7. The deploy job creates a Kind cluster, but the pods show `ImagePullBackOff`.

**Check first:** `kubectl describe pod <name>`. The Events section gives the exact reason.

| Message | Fix |
|---------|-----|
| `unauthorized` or `denied` | The GHCR image is private. Create an image pull secret and add it to the deployment |
| `not found` | The image name or tag is wrong, or the build has not finished |

**Another option for Kind:** pull the image on the runner and load it into the cluster with `kind load docker-image`. Use a specific tag for this. With `latest`, Kubernetes tries to pull from the registry every time by default, even if the image is already loaded.

**Prevention:** run `kubectl rollout status deployment/backend --timeout=120s` after deploying, so the job fails clearly when pods are not healthy.

### Scenario 8. A developer committed an AWS access key to the repository. What do you do?

**Order matters here:**

1. **Disable the key in AWS immediately.** Treat it as stolen, even if the repository is private.
2. Check CloudTrail for anything done with that key.
3. Create a new credential only if one is still needed.
4. Remove the key from the code, then clean the Git history if required.
5. Tell the security team.

**Common wrong answer:** "I will delete the file and push again." The key is still in the Git history.

**Prevention:** turn on secret scanning with push protection, add a Gitleaks check, and move to OIDC so there is no key to leak.

### Scenario 9. News breaks that a popular action you use has been hacked. What is your response?

1. **Find where it is used.** Search all repositories for the action's name.
2. **Stop it.** Disable the affected workflows, or block the action in the organization's Actions settings.
3. **Check exposure.** Review the runs from the attack period and see which secrets those jobs could read.
4. **Rotate those secrets.** Do not wait for proof that they were stolen.
5. **Fix it.** Move to a verified safe commit or another action.

**Prevention:** pin to full SHAs or use the lockfile, allow only approved actions, keep `permissions` small, and let Dependabot propose updates for review.

### Scenario 10. Pull requests from forks fail because secrets are empty. A teammate suggests `pull_request_target`. Do you agree?

**Not as a quick fix.** GitHub hides secrets from fork pull requests on purpose, because anyone can open one.

`pull_request_target` runs with access to secrets. If that workflow also checks out and runs the fork's code, a stranger can steal them. This attack is called a **"pwn request"**.

**Better approach:**

1. Use `pull_request` for build and unit tests, with no secrets.
2. Run the tests that need secrets after the merge, or after a maintainer has reviewed the code.
3. Use temporary test values, like PulseBoard's `test` database password.

**Recent change:** GitHub has tightened this. Newer `actions/checkout` versions refuse to check out fork code in this case by default, and a default policy blocks `pull_request_target` in public repositories.

### Scenario 11. Two developers merge within a minute, and both deployments run together. Production ends up with the older version. How do you prevent it?

**Cause:** the runs overlapped, and the older one finished last.

**Fix:** allow only one production deployment at a time.

```yaml
concurrency:
  group: deploy-production
  cancel-in-progress: false
```

The second deployment now waits for the first. I keep `cancel-in-progress` as `false` because stopping a deployment halfway can leave the system in a mixed state.

**Also:** deploy an image tagged with the commit SHA, so it is always clear which version is live. GitHub does not strictly guarantee the order of waiting runs, so checking the live version after deployment is worthwhile.

### Scenario 12. A new release breaks production, and all images are tagged `latest`. How do you roll back, and what do you change?

**Right now:** get users working again before looking for the root cause.

```bash
kubectl rollout undo deployment/backend -n production
kubectl rollout status deployment/backend -n production
```

**The catch:** if both releases used `latest`, the undo may bring back the same broken image. In that case, deploy the last good image by its digest, or rebuild it from the last good commit.

**Permanent fix:**

- Tag every image with the commit SHA.
- Build once, then promote the **same image** from staging to production.
- Add smoke tests after each deployment.
- With GitOps, roll back with `git revert`, so Git and the cluster stay the same.

**Mention the database too:** if the release changed the schema, rolling back the code alone may not be enough.

### Scenario 13. The pipeline takes 25 minutes and developers are complaining. How do you speed it up?

**Measure first.** Open a few runs and find the slowest job and step. Then work on the biggest one:

1. **Cache** pip, npm and Docker layers.
2. **Run jobs in parallel** and remove any `needs` that is not required.
3. **Split slow tests** across several jobs with a matrix.
4. **Run only what changed**, for example skip the frontend build for a backend change.
5. **Cancel old runs** with `concurrency`.
6. **Move heavy tests** to a nightly schedule and keep quick checks on the PR.
7. **Use a larger runner** if CPU is the limit, after comparing the cost.

**Strong way to finish:** give a number. "In PulseBoard, caching alone cut a run from 72 seconds to 23 seconds."

### Scenario 14. You add a `paths` filter so CI skips documentation changes. Now documentation PRs cannot be merged. Why?

**Cause:** the CI check is **required** by branch protection. When a path filter skips the whole workflow, that check stays "Pending" and the merge is blocked.

**Fix:** always start the workflow, and decide inside it which jobs to run. A job skipped with `if:` counts as successful for a required check.

A clean pattern is one final job, and you make only that job required:

```yaml
jobs:
  ci-result:
    if: ${{ always() }}
    needs: [backend, frontend]
    runs-on: ubuntu-latest
    steps:
      - if: ${{ contains(needs.*.result, 'failure') || contains(needs.*.result, 'cancelled') }}
        run: exit 1
```

It passes when the other jobs pass or are skipped, and fails when any of them fails or is cancelled.

### Scenario 15. The nightly security scan did not run last night. What do you check?

1. **Branch:** scheduled workflows run only from the default branch. Is the file merged to `main`?
2. **Time zone:** cron uses UTC unless the workflow sets another time zone. For example, 2:00 AM IST is 20:30 UTC on the previous day.
3. **Delay:** scheduled runs can be late or even dropped when GitHub is busy, mostly at the start of an hour. Use `17 20 * * *` rather than `0 20 * * *`.
4. **Disabled workflow:** in a public repository, schedules are turned off after 60 days without activity.

**Prevention:** add `workflow_dispatch` so you can run it by hand, and set an alert for when the scan has *not* run. For a job that must run at an exact time, use a dedicated scheduler.

### Scenario 16. In a 4-job matrix, one Windows job fails and the other three show "Cancelled". You need all the results.

**Cause:** `fail-fast` is `true` by default, so one failure cancels the rest of the matrix.

```yaml
strategy:
  fail-fast: false
  matrix:
    os: [ubuntu-latest, windows-latest]
    python: ['3.11', '3.12']
```

**When to use which:** keep `fail-fast: true` for quick feedback and lower cost. Set it to `false` when you want to see exactly which combinations are broken.

**For an experimental version:** use `continue-on-error` for that one combination, so its failure does not fail the whole workflow.

### Scenario 17. Jobs for your self-hosted runner stay "Queued", and yesterday the same runner failed with "No space left on device".

**For the queued jobs, check:**

1. Is the runner online under **Settings → Actions → Runners**?
2. Do the labels in `runs-on` match the runner's labels exactly?
3. Is it busy with another job?
4. Is the runner service running, and can the machine reach GitHub?

**For the disk problem:** unlike a GitHub-hosted runner, this machine is not wiped after each job. Old images and workspaces build up.

```bash
df -h
docker system df
docker image prune -a --filter "until=168h"
```

The last command deletes unused images older than 7 days, so check that nothing else on the machine needs them.

**Permanent fix:** use short-lived runners that handle one job each, for example with ARC on Kubernetes. This solves the disk problem and is safer too.

### Scenario 18. `DB_PASSWORD` works in a normal workflow but is empty inside the reusable deploy workflow. Why?

**Cause:** secrets are not passed to a reusable workflow automatically. The caller has to pass them.

```yaml
jobs:
  deploy-staging:
    uses: ./.github/workflows/reusable-deploy.yaml
    with:
      environment: staging
    secrets:
      DB_PASSWORD: ${{ secrets.DB_PASSWORD }}
```

You can write `secrets: inherit` to pass everything, but naming each secret is safer and clearer.

**If it is an environment secret:** the job **inside** the reusable workflow must set `environment: ${{ inputs.environment }}`. The calling job cannot set `environment` itself.

**Also check:** a misspelled secret name gives an empty value, not an error. Values set with `env:` at the top of the calling workflow are not passed on either.

### Scenario 19. Your company wants to move 50 Jenkins pipelines to GitHub Actions. How would you plan it?

1. **List everything:** pipelines, plugins, credentials, agents and owners. Remove what nobody uses.
2. **Group them:** simple, medium and complex. Many will follow the same pattern.
3. **Build the base first:** reusable workflows, OIDC, runners and security rules.
4. **Pilot:** move two or three low-risk pipelines.
5. **Run both side by side:** compare results before switching, but let only one of them deploy.
6. **Move in groups,** train the teams, then retire Jenkins.

GitHub Actions Importer can convert part of a pipeline automatically. Review its output, because custom Groovy code and special plugins usually need manual work.

**Senior-level point:** do not copy bad pipelines as they are. Also, some on-premise pipelines may have a good reason to stay on Jenkins.

### Scenario 20. Design a safe Terraform pipeline for AWS. How do you make sure nobody applies a bad change?

**Flow:**

1. **On a pull request:** run `terraform fmt -check`, `validate`, a security scan such as Checkov, and then `plan`.
2. **Review:** a teammate reads the plan, looking closely at anything marked *destroy* or *replace*.
3. **After the merge:** create a fresh plan, wait for approval on the `production` environment, then apply that same plan.

**Safety controls:**

- **OIDC with two roles:** a read-only role for `plan` and a separate role for `apply`. Only the `production` environment can use the apply role.
- **Remote state** in S3, with locking and versioning on.
- **`concurrency`**, so two applies never run together.
- **Protect the plan file**, because it can contain sensitive values.
- **A scheduled `plan`** to find changes someone made by hand in the AWS console.

**Link to this session:** your homework, OIDC plus `terraform plan`, is step 1 of this design.

---

## Quick Revision Before the Interview

| If they ask about | Say this first |
|-------------------|----------------|
| Order of jobs | Parallel by default, `needs` sets the order |
| Cache or artifact | Cache is for speed, artifact is for results |
| AWS access | OIDC, no stored keys |
| Production safety | Environment with required reviewers |
| Supply chain security | Pin to a full SHA or use the lockfile |
| Avoiding duplicate YAML | Reusable workflows |
| Overlapping deployments | `concurrency` |
| Rollback | Image tagged with the commit SHA, or `git revert` with GitOps |
