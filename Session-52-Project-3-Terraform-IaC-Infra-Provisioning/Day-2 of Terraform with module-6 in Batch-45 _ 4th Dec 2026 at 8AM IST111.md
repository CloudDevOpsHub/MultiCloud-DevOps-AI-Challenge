## Key Outcomes

The session focused on building and deploying a **three-tier architecture** (web/frontend, middleware/app server, database) on AWS using **Terraform modules**. Students ran the full Terraform workflow — `init`, `validate`, `fmt`, `plan`, `apply`, and `destroy` — against a provided codebase, encountered real errors, and were guided to troubleshoot independently. At least one student (Patel) successfully applied all resources and verified them in the AWS console. The instructor emphasized that the ability to troubleshoot errors is the most valuable interview skill, and provided a structured talking-points framework students can use to present this project in interviews.

---

## Three-Tier Architecture Concepts

- **Three layers:** frontend (web server / presentation), middleware (app server / business logic), and database — each can run on separate VMs and scale independently.
- **Monolithic vs. microservices:** A monolithic app bundles all three layers tightly; microservices decouple them. For 3+ years of experience claims in interviews, monolithic framing is appropriate; microservices implies Kubernetes.
- **Traffic flow example:** The frontend UI is identical for all users; after login/authentication, the middleware applies per-user business logic (e.g., personalized dashboards, enrolled courses), and the database stores the underlying data.
- **Hard coupling caveat:** If middleware fails, the frontend degrades; if the database fails, both upper layers report connection failures — the layers are independent in deployment but tightly dependent at runtime.
- **Public vs. private exposure:** Only the frontend should be publicly accessible; middleware and database should remain private, connected via NAT Gateway.

---

## Terraform Core Concepts Reviewed

### File Structure

Real-world Terraform projects separate concerns across multiple files rather than putting everything in `main.tf`:

|        File        |                              Purpose                              |
|--------------------|-------------------------------------------------------------------|
| `provider.tf`      | Declares cloud provider (AWS/GCP/Azure) and region                |
| `main.tf`          | Calls modules; primary entry point Terraform reads first and last |
| `variables.tf`     | Declares input variables (names, types, defaults)                 |
| `terraform.tfvars` | Assigns actual values to declared variables                       |
| `outputs.tf`       | Exposes post-deployment values (IPs, DNS names, passwords)        |
| `backend.tf`       | Configures remote state storage                                   |
| `versions.tf`      | Locks Terraform and provider versions                             |

Terraform automatically reads all `.tf` files in the working directory — no explicit import or reference between files is needed.

### Key Commands

- **`terraform init`** — Downloads provider plugins, initializes modules, sets up the backend, and creates the `.terraform` folder and lock file. The lock file enforces version consistency so concurrent runs don't conflict.
- **`terraform validate`** — Checks HCL syntax before planning; a failed validate means the code cannot proceed.
- **`terraform fmt`** — Auto-formats code for consistent style; does not change logic.
- **`terraform plan`** — Verifies what will be created, updated, or destroyed by comparing desired state (code) against real-world state; creates/updates the state file; shows `+/-/~` counts.
- **`terraform apply`** — Executes the plan sequentially; resources are created one by one in dependency order.
- **`terraform destroy`** — Removes all resources defined in the current folder's `.tf` files and updates the state file.

### Modules

- A **module** is a reusable collection of Terraform configuration files stored in a subfolder (e.g., `./modules/networking`).
- Modules are called from `main.tf` using a `module` block with a `source` path pointing to the module's location.
- Ready-made modules are available on the **Terraform Registry** (e.g., the AWS VPC module has been downloaded 453+ million times).
- In practice, modules are typically provided by a senior engineer or architect; the DevOps engineer's job is to call them correctly and customize via variables.
- The `source` attribute is the **data source** — it tells Terraform where the module code lives.

### State File

- The **state file** (`terraform.tfstate`) is Terraform's memory — it records the current real-world status of all provisioned resources.
- A backup (`terraform.tfstate.backup`) is maintained automatically; the current file reflects the latest apply, the backup retains the prior state.
- In production, the state file is stored in a **remote backend** (e.g., S3) to prevent loss and enable team collaboration.
- If the state file is deleted, Terraform loses track of existing infrastructure and will attempt to recreate everything from scratch.

### Dependency Graph

- Terraform has **built-in intelligence** to determine resource creation order (e.g., VPC must exist before subnets, subnets before EC2).
- Engineers do not need to manually define ordering — Terraform resolves it automatically from resource references in the code.

### Workspaces

- **Workspaces** allow the same codebase to manage multiple environments (dev, QA, prod) by isolating state per environment.
- Environment-specific values (region, instance size, etc.) are changed via the `variables.tf` / `terraform.tfvars` files.

---

## Project: 40-Resource Three-Tier Architecture

### Architecture Overview

The provided project creates approximately **40 AWS resources** across three modules:

- **Networking module** — VPC, subnets, route tables, Internet Gateway, NAT Gateway, Elastic IPs, security groups
- **Autoscaling module** — Launch template, Auto Scaling Group (min/desired/max instances), Load Balancer with DNS name
- **Database module** — RDS MySQL instance

### Verified Resources (Patel's successful apply)

After fixing all errors, the following were confirmed in the AWS console:

- VPC created
- Subnets, route tables, Internet Gateway, NAT Gateway, Elastic IPs
- Auto Scaling Group (1 instance running)
- RDS database (MySQL, `db.t2.micro` or `db.t3.micro`)
- Load balancer with a DNS name (visible in `outputs.tf`)

### Output File Behavior

- The `outputs.tf` file surfaces post-deployment values to the terminal: load balancer DNS name, database password (masked), instance names.
- **Sensitive outputs** use `sensitive = true` to mask critical values (passwords, PII) in terminal output — a key interview point on securing critical information.

---

## Errors Encountered and Troubleshooting

This section is the core interview material from the session. Students were explicitly told to fix errors themselves.

### Error 1 — Outdated Ubuntu AMI

- **Symptom:** Plan fails with "AMI matching your filter is no longer available in the AWS region."
- **Location:** `modules/autoscaling/main.tf`, line 15 — the AMI filter referenced Ubuntu 18.04, which is no longer available.
- **Fix:** Update the AMI filter to Ubuntu 22.04 or 24.04 (current standard).
- **Interview framing:** "We encountered an OS migration issue — Ubuntu 18 was EOL, so we updated the AMI filter to 24.04 as part of an operating system migration."

### Error 2 — Database Instance Type Not Available on Free Tier

- **Symptom:** Database module fails; error references instance class not supported or not available in the account/region.
- **Location:** Database module, around line 7 — instance class was set to `db.t3.micro` but the account/region didn't support it.
- **Fix:** Change instance class to `db.t2.micro` (free tier compatible) or the correct class available in the account.
- **Interview framing:** "The instance type wasn't available in our environment — we identified the supported compute type from the AWS console and updated the Terraform variable accordingly."

### Error 3 — IAM User / Unauthorized Operation

- **Symptom:** `UnauthorizedOperation` error during plan or apply.
- **Root cause:** The IAM user configured for Terraform lacks sufficient permissions (needs AdministratorAccess or specific resource policies).
- **Fix:** Attach the correct IAM policy to the Terraform user; re-run `aws configure` with valid access key and secret key.

### Error 4 — Plugin/Network Block (Windows Antivirus)

- **Symptom:** Validate fails; provider plugin download blocked.
- **Root cause:** Windows antivirus or corporate network security blocked the plugin download.
- **Fix:** Allow the Terraform plugin URLs through the firewall/antivirus, or run from a machine on an unrestricted network.
- **Interview framing:** "In dev it worked fine, but in prod (different network), the plugin was blocked. We worked with the networking team to whitelist the Terraform registry endpoints."

### Error 5 — Terraform Version / 32-bit vs 64-bit Mismatch

- **Symptom:** Plan fails due to processor architecture mismatch (32-bit Terraform on 64-bit Windows).
- **Fix:** Install the correct 64-bit Terraform binary.
- **Interview framing:** "Our environments had different processor architectures — we standardized on 64-bit for better performance."

### How to Read Errors

- Errors always specify the **module path and line number** (e.g., `module.autoscaling/main.tf line 15`).
- Open the file in VS Code, navigate to the line, read the block, and understand what resource attribute is invalid.
- Use `terraform fmt` first to rule out formatting issues, then address logic/value errors.

---

## Plan Can Succeed While Apply Fails

A critical interview point raised explicitly:

- **Plan** uses read-only AWS API calls — it can succeed even if the IAM user lacks write permissions.
- **Apply** requires write permissions — it will fail if the user only has read access.
- This is a common real-world scenario and a frequent interview question.

---

## Interview Talking Points for This Project

The instructor provided a structured framework for presenting this project:

1. **Role:** "I work as a DevOps/Platform/Infra Engineer at [company], provisioning infrastructure on AWS using Terraform."
2. **Architecture:** "We built a three-tier architecture — frontend, middleware, and database — using approximately [8–40] AWS services."
3. **Modules:** "We used Terraform modules (networking, autoscaling, database) to deploy the infrastructure. Modules were provided by our architect/senior engineer; I called them from `main.tf` and customized via variables."
4. **Troubleshooting (most valuable):** Describe 2–3 specific errors encountered and how they were resolved (AMI outdated → OS migration; instance type unavailable → checked AWS console for supported types; plugin blocked → worked with networking team).
5. **Process:** "We ran `init → validate → fmt → plan → apply`. Plan was reviewed before apply. In our company, apply required team lead approval via PR."
6. **State management:** "State was stored in a remote backend (S3) to prevent corruption and support team collaboration. We maintained current and backup state files."
7. **Sensitive data:** "Passwords and PII were masked in outputs using `sensitive = true`."

**Key advice:** Lead with troubleshooting stories — they signal real experience. Mentioning working at 2 AM, fixing prod issues with the team, or migrating from manual resource creation to modules all add credibility.

---

## Auto Scaling Concepts (Verified in Console)

- **Minimum:** Always-on instance count (e.g., 1) — guarantees availability.
- **Desired:** Target running count under normal load.
- **Maximum:** Upper bound during traffic spikes (e.g., 3) — new EC2 instances are launched from the launch template automatically.
- This is analogous to **Kubernetes HPA** (Horizontal Pod Autoscaler) — same concept, different layer.

---

## Workflow and Prerequisites

**Pre-requisites confirmed for this project:**

- AWS account with IAM user (access key + secret key configured via `aws configure`)
- AWS CLI installed and configured
- Terraform installed (correct architecture — 64-bit)
- Git / GitBash for cloning the repository
- Remote VM or local machine with network access to Terraform registry

**Recommended workflow:**

1. `git clone` the project repository to your machine
2. `cd` into the project folder
3. Run `terraform init` → `terraform validate` → `terraform fmt` → `terraform plan` → `terraform apply`
4. Verify resources in AWS console
5. Run `terraform destroy` after verification to avoid billing charges

**Important:** Always run `terraform destroy` after practice sessions — running resources incur AWS charges even when idle.

---

## Upcoming Topics and Course Roadmap

- **Next class:** Remaining Terraform topics (minor), then transition to **Ansible** (automation).
- **Following week:** Full focus on automation tooling.
- **Student choice session:** A poll will be shared for students to vote on additional topics (e.g., GitHub Actions, advanced Kubernetes).
- **New batch:** Starting in approximately 2–3 weeks; current batch students advised to focus on job applications rather than re-attending the new batch, as repeating content delays job placement by ~6 months.

---

## Action Items

- **All students:** Run `terraform destroy` on any successfully created resources to stop billing.
- **All students:** Fix remaining errors independently (AMI version, instance type, IAM permissions) — instructor will not fix these for students.
- **All students:** Raise a PR for the project code; instructor will review.
- **Sanket (POC account):** Send IAM user credentials to instructor via message; instructor will provide a POC-account-compatible version of the code.
- **Rajvaibhav (Pune):** Send email ID and mobile number in the classroom comments; instructor will connect with a hiring contact (Rajendra Chaudhary / Amit Sharma) for a DevOps role interview.
- **All students:** Review session recordings over the weekend — suggested schedule: 3-hour blocks with breaks, 2–3 sessions per day.
