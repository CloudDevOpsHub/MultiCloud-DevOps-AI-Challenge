## Key Outcomes

- **Terraform** is confirmed as the primary **Infrastructure as Code (IaC)** tool for the course, with **Ansible** serving as the **Configuration Management** tool — both are distinct tools with non-overlapping primary use cases.
- A live demo successfully created an **IAM user ("Nilesh Kusumkar")** in AWS using a 15-line Terraform code file, completing in approximately **2 seconds**, demonstrating the speed advantage of IaC over manual provisioning.
- An **EC2 instance** was also created via Terraform, completing in approximately **22 seconds**, with the state file mechanism explained as Terraform's "memory."
- Students were assigned a **hands-on task**: independently create two AWS resources using Terraform code and submit a pull request for review in the next class.
- The instructor aims to **complete the full project by Friday** so students can update their resumes and begin applying for jobs.

---

## Terraform vs. Ansible: Core Distinction

A significant portion of the session was dedicated to clarifying the difference between the two tools, as this is a common interview question.

### Terraform (IaC Tool)

- Used to **provision infrastructure**: EC2 instances, S3 buckets, Kubernetes clusters, load balancers, databases, IAM resources, and other cloud resources.
- Created by **HashiCorp** in **2014**; approximately 12 years old and the **leading IaC tool** in the market.
- Uses **HCL (HashiCorp Configuration Language)**, a language designed to be both **human-friendly and machine-friendly** — HashiCorp created it because no existing language met both requirements.
- All Terraform code is saved in **`.tf`** **files**.
- Supports over **7,000 providers** (AWS, GCP, Azure, and many others), making it suitable for **hybrid and multi-cloud** environments.

### Ansible (Configuration Management Tool)

- Used for **repeated, automated activities** inside servers: installing packages (Python, Docker), patching, restarting VMs, user management, deploying applications, and maintaining desired state.
- Writes automation instructions in **YAML files** using key-value pairs.
- Best suited when infrastructure already exists and ongoing configuration or maintenance is needed.

### Why Not Use Terraform for Everything?

- Terraform's fundamental behavior is **destroy and recreate**: if you use it to make a small change (e.g., "change a bulb"), it will destroy the entire building and rebuild it, causing outages.
- Conversely, **Ansible can technically provision infrastructure**, but there is no ready-made, well-documented code to do so reliably — it is not feasible in practice.
- **Python scripting** was also discussed as an alternative but rejected: it cannot easily log into servers, track logs, or automate reliably without becoming another manual activity.

### Tool Selection Guide

|             Scenario             |       Recommended Tool        |
|----------------------------------|-------------------------------|
| Multi-cloud / hybrid cloud       | Terraform                     |
| AWS only                         | CloudFormation (or Terraform) |
| Azure only                       | ARM Templates (or Terraform)  |
| GCP only                         | Terraform                     |
| Software config / repeated tasks | Ansible                       |
| On-premise infrastructure        | Terraform (still viable)      |

- **Chef and Puppet** are largely obsolete — used by only ~2–5% of companies and rarely asked about in job interviews.
- **Terraform is used by ~90% of companies; Ansible by ~70%.**

---

## Why IaC? The Business Case

The instructor used a relatable scenario ("Ravi the expert") to illustrate the problems with manual infrastructure management:

- **Speed**: Manual infrastructure provisioning can take **2–4 days** per environment; replicating it five times requires five engineers working in parallel.
- **Consistency**: Manual processes introduce approximately **40% error rates** due to spelling mistakes, incomplete commands, and copy errors.
- **Cost**: Terraform automates what a senior engineer would do manually, reducing dependency on expensive specialists.
- **Knowledge retention**: When an expert leaves, all institutional knowledge leaves with them. Code-based infrastructure ensures any junior engineer can run `terraform init`, `plan`, and `apply` to reproduce the environment.
- **Auditability**: Terraform maintains **state files** that record what was built, when, and in what configuration — providing a versioned history of infrastructure.

---

## Terraform Architecture and Core Concepts

### Workflow Overview

The session walked through the standard Terraform workflow:

1. **Write code** in `.tf` files (HCL language) — stored in a GitHub/IaC repository
2. **`terraform init`** — initializes the backend, downloads provider plugins into a `.terraform` folder, and **locks the** **`main.tf`** **file** (no changes should be made after init without re-running)
3. **`terraform plan`** — connects to the AWS account, gathers current state, writes a **state file**, and previews what will be created/changed/destroyed
4. **`terraform apply`** — executes the plan; resources are created; state file is updated with the latest infrastructure snapshot
5. **`terraform destroy`** — destroys resources; requires specifying the resource name if multiple resources exist in the file

### State File (Terraform's Memory)

- The **state file** is Terraform's memory — it records the current state of all managed infrastructure.
- Two versions are maintained: the **latest state** and the **previous state**, enabling rollback awareness.
- The state file contains **sensitive information** and should not be shared publicly.
- Best practice: store the state file in a **remote backend** (e.g., S3) to prevent loss and enable team collaboration — this was flagged as an upcoming interview question.
- During `apply`, the state file is **locked** (synchronous process) while changes are written, then unlocked.

### Workspaces

- Instead of maintaining separate repositories for dev/QA/production, Terraform supports **workspaces** — separate deployment contexts using the same codebase.
- Code is written once; separate workspaces handle environment-specific deployments.

### Providers

- A **provider** is a plugin that allows Terraform to interact with a specific platform (AWS, GCP, Azure, etc.).
- Provider code and documentation are available at the **Terraform Registry** (`registry.terraform.io`).
- AWS provider documentation contains **ready-made code examples** for every AWS service — students do not need to write code from scratch.

---

## Code Structure: The 15-Line Terraform File

The instructor demonstrated a minimal working Terraform file with three logical blocks:

### Block 1 — Terraform Version Constraint

```plaintext
terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 3.27"
    }
  }
  required_version = ">= 0.14"
}
```

- Specifies the **AWS provider version** (`~> 3.27` means ≥ 3.27, not less) and the **minimum Terraform version** (`>= 0.14`).
- Using `>=` rather than `=` ensures compatibility with newer versions without breaking on upgrades.

### Block 2 — Provider Configuration

```plaintext
provider "aws" {
  profile = "default"
  region  = "us-east-1"
}
```

- Specifies the **AWS profile** (account context) and **region**.
- IAM is a **global service**, so region can be overridden or omitted for IAM-specific resources.
- For **POC accounts** that don't support region specification, the region line can be removed.

### Block 3 — Resource Block

```plaintext
resource "aws_iam_user" "app_server" {
  name = "NileshKusumkar"
}
```

- The **resource type** (`aws_iam_user`) and **local name** (`app_server`) are defined.
- Only **mandatory fields** need to be specified — Terraform takes all remaining configuration as **default values**, just as the AWS console does when you click "Launch Instance" without customizing.
- The local name (e.g., `app_server`) follows **best practice naming conventions** — use descriptive names like `db_server` or `web_server`.

### Key Insight: Minimal Code, Maximum Defaults

- Creating an EC2 instance in the AWS console with 3 clicks uses all default configurations — Terraform behaves identically when only the AMI ID is specified.
- Students were instructed to **write this 15-line code from memory** (pen and paper) and send it to the WhatsApp group as a learning exercise.

---

## Environment Setup: Step-by-Step

### Step 1 — Install Terraform

- Download the **34.8 MB binary** from the official Terraform website.
- Create a `bin` folder on your local machine and paste the binary inside.
- Add the `bin` folder path to **environment variables** (Windows users).
- **Windows 11 issue**: The right-click context menu changed — use **Shift + Right Click** to access the terminal option in a folder.

### Step 2 — Install AWS CLI

- **Windows**: Download the MSI installer (~52.9 MB) and run it.
- **Mac**: Use the provided script installer.
- **Linux**: Run the provided command-line installer.

### Step 3 — Create IAM User for Terraform

- Navigate to **IAM → Users → Create User** with the name `terraform`.
- Create an **Admin group** and attach the `AdministratorAccess` policy.
- Add the Terraform user to the Admin group.
- Generate **Access Key and Secret Key** (CLI use case) and **download the CSV**.

### Step 4 — Configure AWS CLI

- Run `aws configure` in the terminal.
- Enter the **Access Key ID**, **Secret Access Key**, default region, and output format.
- After configuration, Terraform can authenticate with AWS using these credentials.

### Step 5 — Clone the Repository and Run Commands

- Clone the provided GitHub repository using `git clone`.
- Navigate to the `create_user` folder.
- Run `terraform init` → `terraform plan` → `terraform apply`.

---

## Live Demo Results

### IAM User Creation

- Code: 15 lines specifying provider, region, and `aws_iam_user` resource with name "NileshKusumkar"
- Before apply: 19 IAM users existed in the account
- After apply: **20 users** — "NileshKusumkar" created successfully in **~2 seconds**

### EC2 Instance Creation

- Required specifying an **AMI ID** (found via the AWS console Launch Instance screen)
- Additional parameters: **instance type** (T3 micro — note T2 micro is deprecated from free tier), security group, AMI
- Created in **~22 seconds** — longer than IAM user due to EC2 requiring confirmation of running state (pending → running lifecycle)

### Common Issues Encountered

- **Region mismatch**: Code specified `us-east-1` but student searched in a different region — resource was there, just in the wrong region
- **S3 bucket name conflict**: Bucket names are **globally unique** — if a name is already taken by another student's account, it must be changed
- **T2 micro deprecation**: Free tier no longer includes T2 micro; must switch to **T3 micro** or another eligible type
- **Environment variable not set**: Terraform binary not found — solution is to copy the binary directly into the working project folder
- **Windows 11 terminal access**: Use Shift + Right Click or open VS Code terminal as a workaround

---

## Advanced Concepts Introduced

### Variables and Modularization

- The **provider block remains constant** across all Terraform projects using AWS — only the **resource block changes** per use case.
- Best practice (introduced by student Mandhir): keep `main.tf` lean — only define **what resource to create**; pull all values dynamically from a **separate variables file** (`variables.tf`).
- **Modules** allow reuse of resource blocks across environments by passing different variable values.
- This modular structure will be demonstrated fully in the **Friday project class**.

### Tagging and Resource Identification

- Resources created without tags can be identified later by **naming conventions** (e.g., `dev-`, `prod-` prefixes) or **labels**.
- To add tags to existing untagged resources: write new Terraform code with tag definitions and run `terraform apply` — it will **update** rather than recreate.

### Destroy Command

- `terraform destroy` removes resources; if multiple resources exist in one file, you must **specify the resource name** to avoid destroying everything.
- If no resource name is specified, all resources in the state file will be destroyed.

### Remote State Backend

- Storing the state file locally is risky — if deleted, Terraform loses its memory of what was built.
- Solution: configure a **remote backend** (e.g., S3 bucket) to store the state file — this is a common interview question.

---

## Certification and Career Context

- Terraform certification exams **allow open-book access** to the Terraform registry documentation — students can reference code during the exam.
- Companies ask for **5+ years of Terraform experience** because the tool is 12 years old — this is a legitimate expectation.
- Even **2-year experience candidates** are being asked Terraform questions in interviews.
- Mastering Terraform can add **₹5–10 LPA** to a package; combined with other DevOps skills, a **₹30–40 LPA** package is achievable.
- **~90% of companies** use Terraform; it is the dominant IaC tool regardless of cloud provider.

---

## Action Items

- **All students**: Write the 15-line Terraform `main.tf` code **from memory** (pen and paper) and send a photo to the WhatsApp group.
- **All students**: Independently create **two AWS resources** using Terraform (any resources relevant to your job requirements) and submit a pull request.
- **All students**: Watch the session recording at least once before the next class.
- **Students without AWS accounts**: Create an account immediately without disclosing the absence.
- **Anshuman Hingle** (interview today at 2 PM): Review Docker commands, Dockerfile best practices, Docker networking, secrets, and security practices before the interview.
- **Instructor**: Upload missing PPT files (Grafana, MLOps modules) to the classroom portal.
- **Instructor**: Review and approve student pull requests in the next class, running their resource code live.

---

## Next Steps

- **Next class (Friday)**: Full project walkthrough — structured Terraform project with multiple resources, modular file organization (separate `main.tf`, `variables.tf`, `provider.tf`), and CICD integration.
- **No class tomorrow** — students should use the day to practice, complete the assignment, and re-watch the recording.
- **Resume update**: Students should be ready to update resumes after the Friday project session.
- **Job posting**: The instructor shared a job posting (Indore-based company, also offering Bangalore/Hyderabad/Bhopal options or work-from-home) — interested students should share their email and mobile number.
