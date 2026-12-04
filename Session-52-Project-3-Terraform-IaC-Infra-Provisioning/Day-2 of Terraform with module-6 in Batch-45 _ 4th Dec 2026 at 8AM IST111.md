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


# Terraform + Ansible: Complete Project, Troubleshooting & Interview Preparation

**CloudDevOpsHub | Batch-45 | Day-2 Terraform with Modules | 4 December 2026**

This guide combines the Day-2 Terraform session notes, the existing Terraform & Ansible interview Q&A, the three-tier AWS project explanation, and a practical troubleshooting handbook. It is designed for hands-on revision and interview preparation.

> **Important interview guidance:** Explain only the work you actually performed. If you used a module created by a senior engineer, say that you integrated and configured the module; do not claim that you designed every module from scratch. Likewise, describe remote state, approvals, or production practices as implemented only if they were genuinely part of your project.

---

# 1. Project Overview: Three-Tier Architecture on AWS

## 1.1 Project objective

The objective of this project is to provision a three-tier application infrastructure on AWS using Terraform modules. Instead of creating each AWS resource manually from the console, the infrastructure is defined as code and deployed through a repeatable Terraform workflow.

The three application layers are:

1. **Frontend / Web layer:** Receives requests from users and serves the user interface.
2. **Middleware / Application layer:** Handles application logic, authentication, and communication between the frontend and database.
3. **Database layer:** Stores application data, such as user details, course information, and application records.

The layers are deployed separately so that they can be managed and scaled independently. At runtime, however, they depend on each other: if the middleware is unavailable, the frontend may not be able to complete requests; if the database is unavailable, the application may report database connection failures.

## 1.2 High-level architecture

```text
                         Internet Users
                               |
                               v
                    Internet-facing Load Balancer
                               |
                               v
                    Frontend / Web Tier (EC2)
                               |
                               v
                    Middleware / App Tier (EC2)
                               |
                               v
                         RDS MySQL
                         Private Tier

             AWS VPC
             |
             +-- Public Subnets
             |     +-- Internet-facing Load Balancer
             |     +-- Internet Gateway route
             |
             +-- Private Application Subnets
             |     +-- Application / Middleware instances
             |     +-- Outbound access through NAT Gateway
             |
             +-- Private Database Subnets
                   +-- RDS MySQL
```

**Security principle:** Public access should be limited to the frontend entry point (normally the internet-facing load balancer and the required web tier). Application and database resources should not be directly exposed to the internet. Security groups should permit only the required traffic between tiers. A NAT Gateway provides outbound internet connectivity for private subnet resources; it does not make those resources publicly reachable.

## 1.3 Terraform modules used

The project is organised into three main modules.

| Module | Main responsibilities / resources |
|---|---|
| `networking` | VPC, subnets, route tables, Internet Gateway, NAT Gateway, Elastic IPs, and security groups |
| `autoscaling` | Launch template, Auto Scaling Group, EC2 capacity, and Load Balancer |
| `database` | RDS MySQL database instance and related database configuration |

The session described approximately **40 AWS resources** across these modules. The exact count can vary depending on the configuration and optional resources.

## 1.4 Main resources verified during the practical

- VPC
- Public and private subnets
- Route tables and routes
- Internet Gateway
- NAT Gateway and Elastic IPs
- Security groups
- Launch template
- Auto Scaling Group
- EC2 instance launched through the Auto Scaling Group
- Load Balancer and its DNS name
- RDS MySQL database (`db.t2.micro` or `db.t3.micro`, depending on account and region support)

## 1.5 Auto Scaling explanation

The Auto Scaling Group has three important capacity values:

- **Minimum capacity:** The minimum number of instances that should be running.
- **Desired capacity:** The target number of instances under normal conditions.
- **Maximum capacity:** The upper limit to which the group can scale.

For example, if minimum = 1, desired = 1, and maximum = 3, the group normally maintains one instance and can scale out up to three instances when scaling policies and conditions require it.

This is conceptually similar to Kubernetes HPA (Horizontal Pod Autoscaler), but AWS Auto Scaling operates at the EC2 instance / infrastructure layer.

---

# 2. How to Explain This Project in an Interview

## 2.1 Two-minute project explanation

Use this as a speaking template and replace the bracketed details with facts from your own work.

> "In my recent project, I worked on provisioning a three-tier application infrastructure on AWS using Terraform.
>
> The architecture had three main layers: frontend, middleware, and database. We used a VPC with public and private subnets. The internet-facing entry point was the Load Balancer, the application resources were placed in private subnets, and the database was deployed using Amazon RDS MySQL.
>
> We organised the Terraform code into reusable modules: networking, autoscaling, and database. The networking module created the VPC, subnets, route tables, Internet Gateway, NAT Gateway, Elastic IPs, and security groups. The autoscaling module created the launch template, Auto Scaling Group, EC2 capacity, and Load Balancer. The database module provisioned the RDS MySQL instance.
>
> My work included understanding the module structure, configuring input values, running the Terraform workflow, reviewing the plan, applying the infrastructure, and verifying the resources in the AWS console.
>
> During deployment, we faced issues such as an outdated Ubuntu AMI filter, an unsupported database instance class, IAM permission errors, and provider plugin download restrictions. I used the module path and line number in the Terraform error output to locate the problem, corrected the configuration or environment, and ran the workflow again.
>
> We followed `terraform init`, `terraform validate`, `terraform fmt`, `terraform plan`, and `terraform apply`. After verification in the AWS console, we cleaned up the practice environment using `terraform destroy` to avoid unnecessary AWS charges.
>
> This project gave me practical experience with Terraform modules, AWS networking, EC2 Auto Scaling, Load Balancers, RDS, state management concepts, and infrastructure troubleshooting."

## 2.2 Explain your personal contribution clearly

Interviewers often ask: **"What exactly did you do in this project?"**

A clear answer:

> "I worked on the Terraform deployment and validation activities. I reviewed the project structure, understood the input variables and module sources, configured the required values for the AWS environment, executed Terraform commands, reviewed the plan, and applied the configuration. I also troubleshot deployment errors by checking the Terraform module path, line number, AWS region, AMI filter, database instance class, IAM permissions, and local network restrictions. Finally, I verified the created resources in the AWS console."

If you personally wrote the modules, explain which module and resources you implemented. If the modules were supplied by a senior engineer, be transparent:

> "The reusable modules were already available in the project. My responsibility was to understand how they worked, call them from the root module, pass the required variables, deploy them, and troubleshoot environment-specific issues."

## 2.3 Explain the architecture layer by layer

**Frontend / Web tier**

- Receives user requests.
- Is reached through the public entry point / Load Balancer.
- Should expose only the required application ports.

**Middleware / Application tier**

- Handles business logic and application processing.
- Communicates with the frontend and database.
- Should normally remain in private subnets.
- Uses controlled security-group rules to accept traffic only from the required upstream tier.

**Database tier**

- Uses Amazon RDS MySQL in this project.
- Stores application data.
- Should not be directly accessible from the public internet.
- Should accept database traffic only from the application tier.

## 2.4 Explain why modules were used

> "We separated networking, autoscaling, and database resources into modules so that the configuration was easier to understand and reuse. The root `main.tf` called each module using its source path and passed values through variables. This reduced repeated code and made it easier to use the same infrastructure pattern with different environment values."

Example root-module structure:

```hcl
module "networking" {
  source = "./modules/networking"

  # Pass the networking input variables required by the module.
}

module "autoscaling" {
  source = "./modules/autoscaling"

  # Pass the VPC, subnet, security-group and capacity inputs.
  # Use the actual variable names declared by your module.
}

module "database" {
  source = "./modules/database"

  # Pass the database and networking inputs.
  # Use the actual variable names declared by your module.
}
```

The variable names above are explanatory placeholders. Use the actual input variable names from your repository.

## 2.5 Explain the deployment workflow

```bash
git clone <repository-url>
cd <project-directory>

aws configure

terraform init
terraform fmt -recursive
terraform validate
terraform plan
terraform apply
```

After deployment:

1. Check Terraform outputs.
2. Verify the VPC, subnets, routes, NAT Gateway, security groups, EC2 / Auto Scaling Group, Load Balancer, and RDS in the correct AWS account and region.
3. Test connectivity only through the intended application path.
4. Review the resources and costs.
5. For a temporary practice environment, run:

```bash
terraform destroy
```

Do not run `destroy` in a shared or production environment without an approved change and a clear impact review.

## 2.6 Explain state management

> "Terraform state is Terraform's record of the resources it manages. For an individual lab, the state may be local. For a team environment, a remote backend such as S3 is recommended so the state is not dependent on one engineer's laptop. State can contain sensitive values, so access must be restricted. Where supported by the backend setup, state locking helps prevent concurrent operations from updating the same state at the same time."

Do not claim that the classroom project actually used an S3 backend unless you configured and verified it. The session notes recommend remote state for production/team use.

## 2.7 Explain security

Mention these points when they match your implementation:

- Keep application and database resources private.
- Permit only required traffic between security groups.
- Avoid hardcoding credentials in Terraform files.
- Protect Terraform state because it may contain sensitive values.
- Use `sensitive = true` for sensitive Terraform outputs to mask them in normal CLI output. This does not encrypt or remove the value from state.
- Use appropriately scoped IAM permissions rather than granting broad administrator access in production.
- Review the Terraform plan before applying changes.

## 2.8 Explain project challenges using STAR

**Situation:** During deployment of the three-tier AWS infrastructure, Terraform returned an AMI lookup error.

**Task:** Identify why Terraform could not find an AMI and make the deployment work in the target region.

**Action:** I checked the error's module path and line number, opened the AMI data-source filter in `modules/autoscaling/main.tf`, and found that the configuration searched for an outdated Ubuntu 18.04 image. I updated the filter to a supported Ubuntu image for the target region and reran the Terraform workflow.

**Result:** Terraform could find a matching AMI and proceed with planning. I then verified the resulting EC2 / Auto Scaling resources after apply.

Use the same format for the database instance-class, IAM permission, or plugin download issue. State only the result you actually observed.

---

# 3. Terraform Project File Structure

A typical root module can be organised like this:

```text
terraform-three-tier-project/
├── provider.tf
├── versions.tf
├── backend.tf
├── main.tf
├── variables.tf
├── terraform.tfvars
├── outputs.tf
└── modules/
    ├── networking/
    │   ├── main.tf
    │   ├── variables.tf
    │   └── outputs.tf
    ├── autoscaling/
    │   ├── main.tf
    │   ├── variables.tf
    │   └── outputs.tf
    └── database/
        ├── main.tf
        ├── variables.tf
        └── outputs.tf
```

| File | Purpose |
|---|---|
| `provider.tf` | Configures the cloud provider and region |
| `versions.tf` | Defines Terraform and provider version constraints |
| `backend.tf` | Configures remote state storage, if used |
| `main.tf` | Calls modules and/or defines root resources |
| `variables.tf` | Declares input variables |
| `terraform.tfvars` | Supplies environment-specific variable values |
| `outputs.tf` | Exposes useful deployment results such as DNS names |
| Module `main.tf` | Defines resources belonging to that module |
| Module `variables.tf` | Declares module inputs |
| Module `outputs.tf` | Exposes values for other modules or the root module |

Terraform loads all `.tf` files in the same working directory automatically. File names help organise the code; they do not create an execution order.

## 3.1 Important Terraform concepts

### Provider

A provider is a plugin that allows Terraform to communicate with a platform such as AWS, Azure, or Google Cloud.

### Resource

A resource block defines an infrastructure object that Terraform should manage.

```hcl
resource "aws_iam_user" "app_server" {
  name = "example-app-user"
}
```

Here, `aws_iam_user` is the resource type and `app_server` is the local Terraform name.

### Data source

A data source reads information about an existing object or queries available information. For example, an AWS AMI data source can find an image matching a filter.

### Variables

Variables allow reusable configuration instead of hardcoding every value.

### Outputs

Outputs expose useful values after deployment, such as a Load Balancer DNS name.

### State file

`terraform.tfstate` records Terraform's understanding of managed resources. It is not simply a backup of the `.tf` files.

### Dependency graph

Terraform determines resource ordering from references between resources. For example, a subnet that references a VPC depends on that VPC.

### Workspaces

Workspaces provide separate state instances for the same configuration. They can be useful for simple environment separation, but they are not automatically a complete isolation or governance strategy for production environments.

---

# 4. Terraform and Ansible: When to Use Each

| Terraform | Ansible |
|---|---|
| Primarily provisions infrastructure | Primarily configures systems and automates tasks |
| Creates VPCs, subnets, EC2, IAM, RDS, and Load Balancers | Installs packages, configures services, manages files and users, and deploys applications |
| Uses HCL (`.tf` files) | Commonly uses YAML playbooks |
| Maintains infrastructure state | Usually connects to managed hosts and executes tasks |
| Example: create an EC2 instance | Example: install Docker on that EC2 instance |

A common workflow is:

```text
Terraform
   |
   +-- Create VPC, subnets, security groups
   |
   +-- Create EC2 instances
             |
             v
          Ansible
             |
             +-- Install Docker / Python
             +-- Configure packages and services
             +-- Deploy application
             +-- Start or restart services
```

**Interview answer:** "I use Terraform to provision the infrastructure and Ansible to configure the operating system and applications on the provisioned servers. They solve related but different problems and can be used together."

---

# 5. Terraform Troubleshooting Handbook

This section consolidates the deployment issues covered in the session and adds a practical investigation sequence.

## 5.1 General troubleshooting method

When Terraform fails:

1. Read the complete error message. Do not focus only on the last line.
2. Identify the module path, file name, and line number.
3. Open that exact resource or data-source block.
4. Check the AWS account, configured region, credentials, and permissions.
5. Check whether the referenced AMI, instance class, or other service option is available in that region and account.
6. Run formatting and validation.
7. Run `terraform plan` again and review the proposed changes.
8. Apply only after understanding the plan and getting the required approval.
9. Verify the result in AWS.
10. Clean up temporary resources when the lab is complete.

Useful commands:

```bash
terraform fmt -recursive
terraform validate
terraform init
terraform plan
terraform apply
terraform output
terraform state list
terraform destroy
```

Run `terraform init` when the working directory has not been initialised or when provider/module/backend configuration changes require reinitialisation.

## 5.2 Troubleshooting table

| Issue | Common symptom / cause | What to check and do |
|---|---|---|
| Outdated Ubuntu AMI | AMI query returns no results because the filter searches for an old or unavailable image | Check the AMI filter, architecture, virtualization type, owner, and region. Update it to an image that exists in the target region. |
| AMI query returns no results | `Your query returned no results` | Confirm the AWS region and filter values. Check the AMI name pattern and whether the image is available to the account. Do not assume an AMI ID or image name is global across regions. |
| Unsupported RDS instance class | RDS creation fails because the selected class is not supported in the account/region or is not eligible for the intended pricing tier | Check RDS instance-class availability for the target region and engine. Select a supported class and check current pricing/free-tier eligibility before applying. |
| `UnauthorizedOperation` | The IAM identity lacks permission for an API operation | Confirm which identity Terraform is using, inspect the denied action, and grant the minimum required permission through the approved process. |
| Provider plugin download blocked | `terraform init` cannot download provider plugins | Check internet access, proxy, firewall, antivirus, and access to the Terraform Registry/provider distribution endpoints. Work with the network team if required. |
| Terraform architecture mismatch | Terraform binary does not match the machine architecture | Install the correct Terraform build for the operating system and architecture, such as 64-bit on a 64-bit Windows machine. |
| Terraform command not recognised | Terraform is not installed or its binary folder is not in `PATH` | Verify installation, add the Terraform folder to `PATH`, reopen the terminal, and run `terraform version`. |
| Resource not visible in AWS console | Resource was created in a different region or account | Check the active AWS identity and the provider region. Switch the console to the same account and region. |
| S3 bucket name conflict | Bucket name is already owned by another account | Choose a globally unique bucket name and use a consistent naming convention. |
| State file missing | Terraform no longer has the local state it previously used | Stop and investigate before applying. Check backups and remote backend state. Do not blindly apply because Terraform may propose recreating existing infrastructure. |
| State file exposed in Git | State may contain secrets or sensitive infrastructure details | Treat it as a security incident. Restrict access, remove it from repository history where possible, review exposed values, rotate affected secrets, and secure future state storage. |
| Concurrent apply | Two engineers attempt to modify shared state at the same time | Use a backend with state-locking support and a controlled deployment process. Do not bypass a lock without understanding why it exists. |
| Plan proposes replacement | A change affects an attribute that requires resource replacement | Read the plan carefully and identify the replacement-causing attribute. Check lifecycle and dependency impact. Do not apply until the replacement is understood and approved. |
| Apply fails after plan succeeds | The identity may have read permissions but lack required write permissions, or an API/service constraint may block creation | Inspect the exact apply error and denied API action. A successful plan does not prove that apply permissions or all runtime prerequisites are available. |
| Network connectivity failure | Resource cannot reach a required endpoint | Check routes, subnet associations, security-group rules, NACLs, NAT/Internet Gateway paths, DNS, and the destination service. |
| Wrong variable value | Resource is created with an unexpected name, region, size, or configuration | Review variable declarations, `terraform.tfvars`, command-line variable values, and module input wiring. |
| Dependency/order issue | A resource is attempted before a required object exists | Check whether the required resource is referenced correctly. Terraform normally infers dependencies from references. Use explicit dependencies only when a real dependency is not represented by an attribute reference. |
| Sensitive output visible | A secret is printed in terminal output | Mark appropriate outputs as `sensitive = true`, avoid printing secrets, and protect state. Remember that sensitive output masking does not remove secrets from state. |

## 5.3 Detailed troubleshooting: AMI lookup returns no results

Example error:

```text
Error: Your query returned no results. Please change your search criteria and try again.

with module.autoscaling.data.aws_ami.ubuntu,
on modules/autoscaling/main.tf line 15:
```

Likely causes:

- The AMI name filter refers to an old Ubuntu release.
- The image is not available in the selected AWS region.
- The architecture or virtualization filter does not match.
- The owner/filter criteria are incorrect.

Investigation:

```bash
aws sts get-caller-identity
aws configure list
```

Then check the AWS provider region in Terraform and inspect the data source in `modules/autoscaling/main.tf`.

Example filter pattern for Ubuntu 22.04 (verify the exact owner and filters for your project and region):

```hcl
data "aws_ami" "ubuntu" {
  most_recent = true

  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }

  owners = ["099720109477"]
}
```

Ubuntu 24.04 uses the Noble release naming pattern. Confirm the exact matching AMI in the target region before using it.

After updating the filter:

```bash
terraform fmt -recursive
terraform validate
terraform plan
```

**Interview explanation:** "The AMI data source was searching for an outdated Ubuntu image. I checked the module path and line number, verified the region and filter, updated the image query to a supported release, and reran the plan."

## 5.4 Detailed troubleshooting: RDS instance class not supported

Possible reasons:

- The instance class is not offered for the selected engine/version in that region.
- The AWS account or lab environment does not support the selected class.
- The selected class is not eligible for the pricing tier the user expected.

Resolution:

1. Read the exact RDS error.
2. Confirm the AWS region and database engine.
3. Check the available RDS instance classes for that engine and region.
4. Update the Terraform variable or resource argument.
5. Review the plan and estimated cost before applying.

Do not assume that `db.t2.micro` or `db.t3.micro` is always available or free. Availability and pricing depend on current AWS rules, region, engine, and account eligibility.

## 5.5 Detailed troubleshooting: IAM permissions

A plan can sometimes succeed while apply fails.

Why?

- `terraform plan` may need to read existing resources and inspect configuration.
- `terraform apply` must perform write operations such as creating, modifying, or deleting resources.
- An identity with read-only access may therefore be able to plan but not apply.

Resolution:

1. Identify the AWS identity Terraform is using:

```bash
aws sts get-caller-identity
```

2. Read the exact denied action in the error.
3. Check the attached IAM policies, permission boundaries, and any organisation-level restrictions.
4. Request the minimum permissions needed through the normal approval process.
5. Retry the plan and apply after access is corrected.

Avoid using broad `AdministratorAccess` as a routine production fix. It may be used only in a controlled lab when explicitly approved.

## 5.6 Detailed troubleshooting: provider plugin download blocked

Symptoms may occur during `terraform init`.

Check:

- Internet connectivity.
- Corporate proxy configuration.
- Firewall or antivirus rules.
- Whether the machine can reach Terraform Registry and provider download endpoints.
- Whether the organisation uses an approved provider mirror.

The issue may be environmental rather than an HCL syntax issue. Coordinate with the network/security team instead of repeatedly changing valid Terraform code.

## 5.7 Detailed troubleshooting: Terraform version / 32-bit vs 64-bit

Check the installed binary:

```bash
terraform version
```

Install the Terraform release that matches the operating system and CPU architecture. On a typical 64-bit Windows machine, use the 64-bit Terraform binary and ensure the correct executable is in `PATH`.

## 5.8 Detailed troubleshooting: Terraform state

The state file is critical because Terraform uses it to map configuration to real infrastructure.

If state is missing or damaged:

- Stop before running apply or destroy.
- Check whether a remote backend is configured.
- Check available state backups.
- Confirm the AWS resources still exist.
- Follow a controlled state-recovery process with the team.

Never delete or manually edit production state as a first troubleshooting step.

## 5.9 Detailed troubleshooting: Load Balancer or application is unreachable

Check the request path from the outside inward:

1. Is the Load Balancer active and in the intended subnets?
2. Does its security group allow the required inbound application port?
3. Are the target instances registered and healthy?
4. Does the instance security group allow traffic from the Load Balancer security group?
5. Is the application process running and listening on the expected port?
6. Are subnet routes and network ACLs correct?
7. Can the application tier reach the database on the required database port?
8. Are DNS and health-check paths configured correctly?

Do not open every port to `0.0.0.0/0` as a quick fix. Restrict access to the required source and destination.

## 5.10 Safe cleanup checklist

For a temporary learning environment:

```bash
terraform plan -destroy
terraform destroy
```

Then verify in the AWS console that the resources have been removed. Check especially for resources that may continue to incur charges, such as NAT Gateways, Load Balancers, RDS instances, and unattached Elastic IPs.

For shared or production environments, follow the approved change process. Never destroy shared infrastructure just to clean up a local exercise.

---

# 6. 20 Terraform + Ansible Interview Questions and Answers

### 1. What is Infrastructure as Code (IaC), and why do we use it?

**Answer:** Infrastructure as Code means defining and managing infrastructure through code instead of creating and configuring every resource manually. Tools such as Terraform can provision resources like EC2 instances, S3 buckets, IAM resources, databases, Load Balancers, and networks.

IaC improves repeatability, consistency, speed, reviewability, and collaboration. Teams can review infrastructure changes through version control and reproduce environments using the same configuration.

### 2. What is the difference between Terraform and Ansible?

**Answer:** Terraform is primarily used to provision infrastructure. For example, it can create an EC2 instance, VPC, subnet, IAM resource, or database.

Ansible is primarily used for configuration management and automation on existing servers. It can install Docker or Python, manage users and files, configure services, patch systems, and deploy applications.

A common workflow is to use Terraform to create the infrastructure and Ansible to configure the servers.

### 3. Why should we not use Terraform for every server configuration task?

**Answer:** Terraform is designed mainly to manage infrastructure resources. Repeated operating-system and application configuration tasks are usually easier to manage with a configuration-management tool such as Ansible. Using the appropriate tool helps keep infrastructure lifecycle management separate from server configuration.

### 4. What language does Terraform use?

**Answer:** Terraform uses HashiCorp Configuration Language (HCL). Terraform configuration is generally stored in `.tf` files, such as `main.tf`, `provider.tf`, and `variables.tf`.

### 5. What is a Terraform provider?

**Answer:** A provider is a plugin that allows Terraform to communicate with a platform or service. The AWS provider allows Terraform to create and manage AWS resources. Providers are also available for Azure, Google Cloud, and many other platforms.

### 6. Explain the Terraform workflow.

**Answer:** A common workflow is:

1. Write configuration in `.tf` files.
2. Run `terraform init` to initialise the working directory and download required providers/modules.
3. Run `terraform fmt` to format the configuration.
4. Run `terraform validate` to check configuration syntax and internal consistency.
5. Run `terraform plan` to preview proposed changes.
6. Review and approve the plan.
7. Run `terraform apply` to create or update infrastructure.
8. Verify the resources.
9. Run `terraform destroy` only when the managed environment should be removed.

### 7. What does `terraform init` do?

**Answer:** It initialises a Terraform working directory. It downloads the required provider plugins, prepares modules, and configures the backend. It creates the local `.terraform` working directory and a dependency lock file when applicable.

### 8. What is the purpose of `terraform plan`?

**Answer:** `terraform plan` previews the changes Terraform intends to make by comparing the configuration with the state and available information from the provider. It shows which resources may be created, updated, or destroyed. It is a review step before apply.

### 9. What does `terraform apply` do?

**Answer:** `terraform apply` executes the proposed infrastructure changes. It creates, updates, or deletes resources as required by the configuration and approved plan, then records the results in Terraform state.

### 10. What is the Terraform state file?

**Answer:** The state file records Terraform's knowledge of the infrastructure it manages and maps configuration resources to real infrastructure objects. It is important for planning future changes. It may contain sensitive values, so it must be protected.

### 11. Why should we use a remote backend for Terraform state?

**Answer:** A local state file on one engineer's laptop is a collaboration and availability risk. A remote backend such as S3 provides a shared state location and supports team workflows. Access must be restricted because state can contain sensitive information. Use locking where supported by the backend design.

### 12. What is state locking?

**Answer:** State locking prevents multiple Terraform operations from modifying the same state at the same time when the configured backend supports locking. It helps reduce conflicting updates during team deployments.

### 13. What are Terraform workspaces?

**Answer:** Workspaces provide separate state instances for the same Terraform configuration. For example, teams may use development, QA, and production workspaces. Environment-specific values still need to be managed carefully. Workspaces alone do not provide complete production isolation.

### 14. What is the purpose of `provider.tf`?

**Answer:** It commonly contains provider configuration, such as the AWS provider and region. Keeping provider configuration separate from resources makes the project easier to understand and maintain.

### 15. What is the purpose of `variables.tf` and `terraform.tfvars`?

**Answer:** `variables.tf` declares the input variables and their types/defaults. `terraform.tfvars` supplies values for those declared variables. This separation makes configuration reusable across environments without hardcoding every value in resource blocks.

### 16. What are Terraform modules?

**Answer:** Modules are reusable collections of Terraform configuration. A root module can call child modules using a `module` block and a `source` path. Inputs are passed through variables and useful results can be exposed through outputs.

### 17. What is the difference between a resource type and a local resource name?

**Answer:** In `resource "aws_iam_user" "app_server"`, `aws_iam_user` is the resource type and `app_server` is the local name used to reference that resource in the Terraform configuration.

### 18. How does Terraform help in a multi-cloud environment?

**Answer:** Terraform has providers for AWS, Azure, Google Cloud, and other platforms. Teams can use a common IaC workflow while defining provider-specific resources and configurations for each cloud.

### 19. What is the purpose of tags in AWS resources managed by Terraform?

**Answer:** Tags help identify and organise resources by application, environment, owner, or purpose. They support cost allocation, inventory, and operations. If a resource supports in-place tag changes, Terraform can update the tags through configuration and apply.

### 20. What is the difference between `terraform destroy` and manually deleting a resource in the AWS console?

**Answer:** `terraform destroy` removes resources managed by the current Terraform state and updates that state. Manual deletion in the AWS console does not automatically update Terraform configuration or state. This can cause drift, so teams should use controlled Terraform workflows for managed infrastructure.

---

# 7. 20 Scenario-Based Terraform + Ansible Questions and Answers

### 1. Scenario: Your team needs the same AWS infrastructure in development, QA, and production. What would you use?

**Answer:** I would use reusable Terraform configuration and modules, with environment-specific input values. Workspaces can provide separate state instances for suitable use cases. For production, I would also consider stronger separation such as separate accounts, state backends, access controls, and deployment approvals. I would review the plan for each environment before applying it.

### 2. Scenario: An EC2 instance is running, and you need to install Docker and Python whenever a new server is created. Which tool would you choose?

**Answer:** I would use Ansible for this configuration task. Terraform can provision the EC2 instance, and Ansible can connect to it to install packages and configure services. This keeps infrastructure provisioning separate from operating-system configuration.

### 3. Scenario: Your manager asks you to create an IAM user through code. How would you do it?

**Answer:** I would configure the AWS provider and define an `aws_iam_user` resource in a Terraform file. Then I would run init, validate, and plan, review the proposed change, and apply it using an identity with the required permissions. Finally, I would verify the resource in the correct AWS account.

### 4. Scenario: Terraform completed successfully, but you cannot find the EC2 instance in the AWS console. What would you check?

**Answer:** I would first check the AWS identity and region configured in Terraform. Then I would confirm that the console is showing the same AWS account and region. I would also inspect Terraform outputs and state to confirm which resource was created.

### 5. Scenario: Two engineers try to create an S3 bucket with the same name. One gets a bucket-name conflict. Why?

**Answer:** S3 bucket names are globally unique within the relevant AWS partition. If another account owns the name, the second engineer must choose another name. I would use a naming convention with an application, environment, and unique suffix.

### 6. Scenario: Terraform is not recognised as a command on Windows. How would you troubleshoot it?

**Answer:** I would check whether Terraform is installed and whether the directory containing `terraform.exe` is included in the system `PATH`. I would reopen the terminal and run `terraform version`. If needed, I would correct the installation and PATH configuration.

### 7. Scenario: You have written Terraform code but have not initialised the project. What should you do?

**Answer:** I would run `terraform init` from the root project directory. It initialises the working directory and downloads the required providers and modules. Then I would format, validate, and plan the configuration.

### 8. Scenario: The Terraform plan shows that a resource will be destroyed and recreated, but you intended only a small change. What would you do?

**Answer:** I would not apply immediately. I would inspect the plan and identify the attribute causing replacement. I would check the resource documentation and dependencies, estimate downtime and data impact, and discuss the change with the team. If the task is ongoing server configuration, I would consider whether Ansible is more appropriate.

### 9. Scenario: Your team stores Terraform state on one engineer's laptop. That engineer leaves and the laptop is unavailable. What is the risk?

**Answer:** The team may lose the state information needed to manage the existing infrastructure safely. I would check for a backup and recommend a secured remote backend such as S3, with controlled access and locking support where appropriate.

### 10. Scenario: A Terraform state file is accidentally pushed to a public GitHub repository. What would you do?

**Answer:** I would treat it as a security incident. I would restrict access, remove the exposed file from repository history where possible, inspect what sensitive values were exposed, rotate affected credentials or secrets, and move state to secure storage. I would also add state files and other sensitive files to `.gitignore` and review repository controls.

### 11. Scenario: Two engineers run `terraform apply` at nearly the same time against shared state. What helps protect the state?

**Answer:** State locking helps prevent concurrent operations from modifying the same state simultaneously when supported by the backend. I would use a remote backend with locking support and follow a controlled deployment process. I would not force-unlock without investigating the existing lock.

### 12. Scenario: Your EC2 configuration has an AMI ID but deployment fails because the AMI cannot be found. What would you check?

**Answer:** I would confirm that the AMI exists in the configured region and is accessible to the account. AMI IDs are region-specific. If the project uses an AMI data source, I would inspect the name, owner, architecture, and virtualization filters. I would update the query to match an available image and run plan again.

### 13. Scenario: Your RDS database creation fails because the instance class is unavailable. What would you do?

**Answer:** I would check the exact error, region, database engine, and available RDS instance classes. I would update the class to one supported by that environment and check pricing and eligibility before applying. I would not assume that a particular micro instance is available in every region or account.

### 14. Scenario: Your Terraform apply takes longer to create an EC2 instance than to create an IAM user. Is this necessarily a failure?

**Answer:** No. Different AWS resources have different provisioning times. An EC2 instance has to move through its lifecycle states and may take longer than an IAM user. I would inspect the Terraform output and the resource status in AWS before deciding that it failed.

### 15. Scenario: Your `main.tf` contains many hardcoded values and is difficult to maintain. How would you improve it?

**Answer:** I would move configurable values into input variables and environment-specific values into `.tfvars` files. I would separate provider and output configuration where useful, and group repeated infrastructure patterns into reusable modules.

### 16. Scenario: Your team wants to use the same network design for several applications with different CIDR ranges and names. How can Terraform help?

**Answer:** I would create a reusable networking module and expose values such as VPC CIDR, subnet CIDRs, environment name, and tags as input variables. Each application could call the module with its own values. This reduces duplicated code and improves consistency.

### 17. Scenario: An EC2 instance is created, but Docker is not installed. Would you change the Terraform EC2 resource?

**Answer:** I would first check whether the project is responsible only for provisioning or also for configuring the operating system. If Docker installation is part of server configuration, I would use Ansible or another configuration-management approach to install and verify Docker. Terraform would continue to manage the EC2 lifecycle.

### 18. Scenario: Your project has several resources, but you need to remove only one. How would you avoid deleting everything?

**Answer:** I would identify the exact Terraform resource address, inspect its dependencies and impact, and use an approved targeted operation only when appropriate. I would review the plan before execution. I would not run an unrestricted destroy because it can remove all resources managed by the current state.

### 19. Scenario: A plan succeeds, but apply fails with `UnauthorizedOperation`. What is your approach?

**Answer:** I would identify the AWS identity used by Terraform and read the exact denied API action. Plan may succeed with read permissions while apply requires write permissions. I would request the minimum additional permission through the approved process and retry after access is corrected.

### 20. Scenario: Your team has completed the three-tier Terraform project and wants to demonstrate it in an interview. What evidence would you prepare?

**Answer:** I would prepare a Git repository with the root Terraform files and modules, a README containing the architecture and deployment steps, and evidence of a successful plan and deployment. I would show the VPC, subnets, routing, security groups, Auto Scaling Group, Load Balancer, and RDS resources in AWS. I would explain the errors I solved, how state is managed, how sensitive values are protected, and how the temporary environment was cleaned up.

---

# 8. Additional Project-Specific Troubleshooting Interview Stories

Use these as examples. Adapt the outcome to what you personally observed.

## Story 1: Outdated Ubuntu AMI

**Question:** Tell me about a Terraform issue you faced and how you resolved it.

**Answer:** "During deployment, the AMI data source returned no results. I checked the error output and found the exact file and line in the autoscaling module. The filter was searching for an older Ubuntu 18.04 image that was no longer available in the expected environment. I checked the region and AMI filter, updated it to a supported Ubuntu image, and reran validation and plan."

## Story 2: RDS instance class unavailable

**Question:** What did you do when your database module failed?

**Answer:** "The RDS configuration used an instance class that was not supported in the target environment. I checked the exact AWS error, confirmed the region and engine, and selected a supported instance class. I then reviewed the Terraform plan and checked the cost implications before applying."

## Story 3: IAM permission failure

**Question:** Why can Terraform plan work but apply fail?

**Answer:** "Plan and apply do not necessarily require the same permissions. A user may be allowed to read resource information but not create or modify resources. I checked the AWS identity and the denied action, then requested the required permission through the approved access process."

## Story 4: Plugin download blocked

**Question:** Have you faced a Terraform issue that was not caused by Terraform code?

**Answer:** "Yes. Provider installation was blocked by a local or corporate network restriction. I checked connectivity, firewall and antivirus restrictions, and the provider download endpoint. We needed the network path to be allowed before Terraform could initialise successfully."

## Story 5: Region mismatch

**Question:** Terraform says deployment succeeded, but the resource is not visible. What could be wrong?

**Answer:** "The provider may be configured for a different AWS region from the one currently selected in the console. I would check the provider configuration, AWS identity, and console region before assuming the resource was not created."

---

# 9. Quick Revision: Terraform Commands

| Command | Purpose |
|---|---|
| `terraform init` | Initialise the working directory and download providers/modules |
| `terraform fmt` | Format Terraform configuration |
| `terraform fmt -recursive` | Format root and nested module configuration |
| `terraform validate` | Validate configuration syntax and consistency |
| `terraform plan` | Preview infrastructure changes |
| `terraform apply` | Apply infrastructure changes |
| `terraform output` | Display configured outputs |
| `terraform state list` | List resources tracked in state |
| `terraform destroy` | Destroy resources managed by the current state |
| `aws configure` | Configure AWS CLI credentials and defaults |
| `aws sts get-caller-identity` | Show the active AWS account and identity |
| `git clone <repository-url>` | Clone a Git repository |

## 9.1 Quick revision: key concepts

| Concept | Remember |
|---|---|
| Terraform | Infrastructure provisioning / IaC |
| Ansible | Configuration management and automation |
| HCL | Terraform configuration language |
| `.tf` | Terraform configuration file extension |
| Provider | Plugin that communicates with a platform |
| Resource | Infrastructure object managed by Terraform |
| Data source | Reads or queries information from a provider |
| State file | Records Terraform-managed infrastructure |
| Remote backend | Shared remote state storage, such as S3 |
| State locking | Helps prevent concurrent state modifications |
| Workspace | Separate state instance for the same configuration |
| Variables | Make configuration reusable |
| Modules | Reusable Terraform configuration |
| Outputs | Expose useful values after deployment |
| Tags | Help identify and organise cloud resources |
| Auto Scaling Group | Maintains EC2 capacity within configured limits |
| NAT Gateway | Allows private subnet resources to initiate outbound internet connections |
| Load Balancer | Distributes incoming traffic across targets |

---

# 10. Practical Student Checklist

## Before deployment

- [ ] AWS account access is available.
- [ ] AWS CLI is installed.
- [ ] `aws configure` is completed with an approved identity.
- [ ] `aws sts get-caller-identity` shows the expected account.
- [ ] Terraform is installed with the correct OS architecture.
- [ ] Git is installed and the repository is cloned.
- [ ] The AWS region is confirmed.
- [ ] The project variables and module inputs are understood.

## During deployment

- [ ] Run `terraform init`.
- [ ] Run `terraform fmt -recursive`.
- [ ] Run `terraform validate`.
- [ ] Run `terraform plan`.
- [ ] Read the full plan and check for unexpected replacement or deletion.
- [ ] Apply only after review / approval.
- [ ] Verify resources in the correct AWS account and region.
- [ ] Verify Load Balancer DNS and target health.
- [ ] Verify database and network placement.

## After deployment

- [ ] Record the issues encountered and how they were fixed.
- [ ] Commit only appropriate project files.
- [ ] Never commit credentials, private keys, or Terraform state.
- [ ] Add sensitive/local files to `.gitignore`.
- [ ] Run `terraform destroy` for a temporary lab when finished.
- [ ] Verify that billable resources have been removed.

---

# 11. Suggested `.gitignore` for a Terraform Repository

```gitignore
# Terraform working directory
.terraform/

# Terraform state files
*.tfstate
*.tfstate.*
*.tfstate.backup

# Variable files may contain environment-specific or sensitive values
*.tfvars
*.tfvars.json

# Crash logs
crash.log
crash.*.log

# Local override files
override.tf
override.tf.json
*_override.tf
*_override.tf.json

# CLI configuration
.terraformrc
terraform.rc

# Sensitive local credentials
*.pem
*.key
.env
```

If the team intentionally versions non-sensitive example `.tfvars` files, use a naming convention such as `example.tfvars` and review the contents before committing. Do not commit real secrets.

---

# 12. Final Interview Tips

1. Start with the business goal and architecture, not a list of Terraform commands.
2. Explain the three tiers and why the application and database tiers should be private.
3. Explain what each Terraform module creates.
4. Be clear about which parts you personally implemented, configured, deployed, and troubleshot.
5. Explain at least two real errors in detail: symptom, root cause, fix, and verification.
6. Explain the difference between plan and apply permissions.
7. Explain why state must be protected and why teams use remote backends.
8. Explain why Terraform and Ansible are complementary.
9. Never say that `sensitive = true` encrypts a secret or removes it from state.
10. Never claim production experience, remote state, approval workflows, or a successful result unless you can explain and support it.

**Best practice for students:** First answer each interview question aloud without looking at the notes. For scenario questions, structure the answer as: **Problem → Investigation → Root cause → Fix → Verification → Prevention.**

---

# Source Material Integrated

This guide was prepared by combining the two uploaded Markdown documents:

1. **Day-2 of Terraform with module-6 in Batch-45 – 4 December 2026:** session outcomes, three-tier architecture, Terraform modules, state, workspaces, AWS resources, deployment workflow, troubleshooting issues, and project interview talking points.
2. **Terraform & Ansible Interview Preparation:** the existing 20 interview questions, 20 scenario-based questions, command revision, and concept revision.

The troubleshooting handbook and project explanation organise the session material into a single interview-preparation guide. Additional practical notes are included where needed to make the steps clearer; always verify environment-specific AWS availability, permissions, and pricing before deployment.

   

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
