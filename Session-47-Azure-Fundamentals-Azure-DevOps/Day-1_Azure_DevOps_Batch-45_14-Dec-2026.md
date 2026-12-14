# Day 1 – Azure DevOps | Batch 45
**Date:** 14th December 2026, 8:00 AM IST
**Community:** CloudDevOpsHub – Multi-Cloud + DevOps with AI Bootcamp

---

## Key Takeaways

This session introduced **Microsoft Azure** for the first time and compared the main services of AWS, GCP and Azure in detail. The key point: the services on all three platforms differ mainly in **name and about 5–10% of their features**. The core concepts are the same.

We also covered the difference between **Azure Portal** and **Azure DevOps**. Azure Portal is where you manage cloud resources. Azure DevOps is where you manage code, work tracking and CI/CD pipelines.

The **Landing Zone** concept (how Tenant, Management Group and Subscription are structured) was explained in detail. Tomorrow's session is a full hands-on practical on the **YouTube Clone** project.

---

## Azure vs AWS vs GCP: Service Comparison

### Compute & Virtual Machines

- **AWS** has EC2, **GCP** has Compute Engine VM Instances, and **Azure** has Virtual Machines. All three do the same job.
- VMs are used to host production web servers and application backends.

### Storage Services

- **Object Storage:** S3 in AWS, Cloud Storage in GCP, Blob Storage in Azure.
- **Blob = Binary Large Object.** It's object storage for large unstructured data like images, videos, backups and logs. Companies often use it to store application logs.
- **Block Storage:** Disks attached to a VM. EBS in AWS, Persistent Disk in GCP, Managed Disks in Azure. Usually attached to one instance at a time.
- **File Storage:** Works like NFS and can be mounted by many instances at once. EFS in AWS, Filestore in GCP, Azure Files in Azure.
- **Cold / Archive Storage:** Glacier in AWS, Coldline/Archive classes in GCP, Cool/Cold/Archive access tiers in Azure Blob Storage.

### Databases

- **Relational DB:** RDS in AWS, Cloud SQL in GCP, Azure SQL Database in Azure.
- Azure SQL Database is a **fully managed relational database** built on Microsoft SQL Server technology.
- If the application has Microsoft dependencies (.NET, SQL Server), Azure SQL Database is a natural fit.
- Azure also offers managed PostgreSQL and MySQL (Azure Database for PostgreSQL / MySQL – Flexible Server).

### Networking

- **Virtual Network:** VPC in AWS, VPC in GCP, **VNet** in Azure. It creates an isolated network environment.
- A VNet supports public/private subnets, **Network Security Groups (NSGs)** (similar to AWS security groups) and IP whitelisting.

### Containers & Kubernetes

- **Managed containers (without Kubernetes):** ECS / Fargate in AWS, Cloud Run in GCP, Azure Container Instances (ACI) / Azure Container Apps in Azure.
- **Kubernetes:** EKS in AWS, GKE in GCP, **AKS** in Azure. In AKS, Azure manages the control plane for you; you manage the worker node pools.

### Serverless Computing

- **Lambda** in AWS, **Cloud Functions** (Cloud Run functions) in GCP, **Azure Functions** in Azure. All three are event-driven.
- Project example: when an image is uploaded to Blob Storage, an Azure Function triggers automatically and compresses it using a Python script.

### Messaging & Notifications

- **Queue services:** SQS in AWS, Pub/Sub in GCP, Azure Queue Storage / Azure Service Bus in Azure. Kafka and RabbitMQ fall in the same category.
- **Notifications / Events:** SNS in AWS; Azure Event Grid, Service Bus Topics and Notification Hubs in Azure.

### Monitoring & Logging

- AWS has CloudWatch (logging and monitoring together). GCP has Cloud Monitoring and Cloud Logging as separate services. Azure has **Azure Monitor** (with Log Analytics and Application Insights).
- Besides native tools, Prometheus, Grafana, Datadog and Splunk are widely used.

### Identity Management

- IAM in AWS, IAM in GCP, **Microsoft Entra ID** (formerly Azure Active Directory) in Azure.
- Companies that already use Microsoft Outlook/Teams (Microsoft 365) are already using Entra ID, so Azure fits easily into their setup.

### CDN (Content Delivery Network)

- AWS has **CloudFront**, with 700+ Points of Presence (POPs) worldwide. GCP has Cloud CDN. Azure has **Azure Front Door** (Azure CDN).
- A CDN keeps a copy of the frontend/static content at edge locations, so users are served from the nearest server.
- Example: Netflix and other streaming services rely heavily on CDNs.

### Quick Reference Table

| Service Category | AWS | GCP | Azure |
|---|---|---|---|
| Virtual Machine | EC2 | Compute Engine (VM Instance) | Virtual Machine |
| Object Storage | S3 | Cloud Storage | Blob Storage |
| Block Storage | EBS | Persistent Disk | Managed Disks |
| File Storage | EFS | Filestore | Azure Files |
| Relational DB | RDS | Cloud SQL | Azure SQL Database |
| Kubernetes | EKS | GKE | AKS |
| Serverless | Lambda | Cloud Functions | Azure Functions |
| Networking | VPC | VPC | VNet |
| Identity | IAM | IAM | Microsoft Entra ID |
| CDN | CloudFront | Cloud CDN | Azure Front Door / CDN |
| Monitoring | CloudWatch | Cloud Monitoring | Azure Monitor |
| Messaging | SQS / SNS | Pub/Sub | Service Bus / Event Grid |

---

## Why Multi-Cloud Matters

- Companies ask for **multi-cloud** skills because different applications may run better on different clouds.
- **If you're on the bench** and the only open project is on Azure, you can't say "no". That's why you need to know all three clouds.
- Once you know one cloud well, you can work on any cloud. It's like driving: if you can drive one car, you can drive another.
- **Oracle Cloud example:** with AWS/GCP experience, picking up Oracle Cloud was easy.

---

## Azure Landing Zone & Account Structure

### Tenant, Management Group, Subscription

- **Tenant** = the organization's whole identity boundary (one Entra ID directory). For example, all of TCS's Azure setup lives under one tenant.
- **Management Group** = a container for applying policies, rules and access control. Subscriptions sit under management groups.
- **Subscription** = the billing and access boundary. A separate subscription is created to keep one project's billing separate.
- **Resource Group** = a logical folder inside a subscription that holds related resources (VMs, storage, DBs).
- **Landing Zone** = the concept of building this whole structure properly from day one:
  **Tenant → Management Group → Subscription → Resource Group → Resources**

### Important Precautions

- For learning, **don't create multiple subscriptions**. Otherwise you'll end up with several separate billing accounts.
- Cancelling a subscription deletes all of its resources (after a short retention period).
- In AWS, everything is managed inside an account (Organizations is used for multiple accounts). In GCP, resources live in separate projects, each linked to a billing account.

---

## Azure DevOps: Five Core Services

Azure DevOps gives you five integrated tools on one platform:

| Azure DevOps Service | Equivalent Tool |
|---|---|
| **Boards** | Jira (tickets / stories / sprints) |
| **Pipelines** | Jenkins / GitHub Actions |
| **Repos** | GitHub / GitLab (source code, version control) |
| **Test Plans** | Manual and exploratory testing tools |
| **Artifacts** | Nexus / JFrog Artifactory |

### Boards & Sprint Planning

- Boards follow the hierarchy **Epic → Feature → User Story → Task**.
- **Epic** = the whole initiative (e.g., the YouTube Clone). **Story** = a feature or user requirement. **Task** = an individual work item.
- **Sprint** = a fixed iteration, usually 2 weeks (14 days), with a set start and end date.
- Whether an urgent backlog ticket goes into the current sprint or the next one is decided by the Scrum Master / team.

### Repos

- Azure DevOps projects are **private by default**. Public projects are possible only if an org admin enables the "Allow public projects" policy.
- Git commands are used to push code; the code structure stays the same as on GitHub.

### Pipelines & Agents

- **Trigger:** when code is pushed to a specific branch, CI starts automatically.
- Pipelines need compute to run on, called **agents**:
  - **Microsoft-hosted agents:** managed by Microsoft, fresh VM every run.
  - **Self-hosted agents:** your own VM/server, similar to GitLab Runners or Jenkins agents.
- An **NPM project pipeline** flow: install dependencies → build → publish artifact → deploy.

### Wiki

- The Wiki holds project documentation: runbooks, process documents and blog-style pages.

---

## Creating an Azure Account

- **Requirements:** a Microsoft account (Outlook/Hotmail email), a credit/debit card, and a mobile number.
- The free account gives some free credits for the first month, plus a set of popular services free for a limited time and some services that are always free. (Check the current offer on the Azure free account page.)
- A **debit card** also works for sign-up.
- If you have a Windows laptop, you may already have an Outlook/Microsoft account.
- Cancelling the subscription is optional, but it deletes all resources.

---

## Tomorrow's Practical Session

- Full hands-on practical on the **YouTube Clone** project.
- Flow: push code to Azure Repos → pipeline triggers → agent builds → application deploys.
- The project code is publicly available on GitHub. Download it locally and push it to Azure Repos.
- **Three components:** Frontend (Angular), Backend (Node.js / NestJS), Database (PostgreSQL).

---

## Advice on Multi-Tier Application Deployment (from Anuj's question)

- **Step 1:** Run all three (Frontend, Backend, DB) on a single VM. First get the application working.
- **Step 2:** Move the DB to a separate VM and verify connectivity.
- **Step 3:** For more scalability, migrate to a managed DB service (RDS / Azure Database for PostgreSQL).
- A valid architecture: web tier in a public subnet, app server + DB in private subnets inside the VNet/VPC.

---

## Resume Review – Key Points

### General Tips

- Choose your **city location** carefully. Writing a smaller city (e.g., Jaipur) can make recruiters offer a lower package. Write the city you want to work in.
- Compress **3 pages into 2 pages**.
- Remove table formatting; it causes problems with formatting and ATS parsing.
- Don't write "fresher" in your profile line. Mention your experience/training instead.

### Individual Feedback

- **Pranav:** Jobless for 2 years. A job opportunity is available if he can relocate to Vizianagaram. Decide and send a message.
- **Rajveer:** Remove Jaipur, write Bangalore. A B2 German certification would help for the Germany Opportunity Card.
- **Ravi:** Too much content. Keep cloud-related content, remove the rest, and make the project section prominent.
- **Shankar:** Write "Cloud DBA" or "Database Engineer + Cloud". With only a DB background visible, recruiters won't consider you for cloud roles.
- **Pratibha:** Take a 15-minute demo session on GitHub Actions and present it in an upcoming session.
- **Gopal:** Remove "Linux Administrator". Keep the focus on Cloud Engineer and move front-end skills to a secondary position.

---

## Action Items

- **All participants:** Create an Azure free account (Microsoft email + debit/credit card required). Don't create unnecessary subscriptions.
- **All participants:** Be ready to download the YouTube Clone code from GitHub and push it to Azure Repos.
- **Pratibha:** Build a small working GitHub Actions project and be ready to demo it within 5 days.
- **Pranav:** Decide on relocating to Vizianagaram and message Vikas.
- **Rajveer:** Bring the resume down to 2 pages; change location to Bangalore.
- **Anyone with a pending resume:** Upload it via the form link for technical questions or a resume review.

---
---

# 50 Interview Questions & Answers – Azure, Multi-Cloud & Azure DevOps

## Section A: Azure Fundamentals & Account Structure

**1. What is a Tenant in Azure?**
A tenant is a dedicated instance of Microsoft Entra ID that represents an organization. It is the top-level identity boundary: all users, groups, app registrations and subscriptions trust one tenant.

**2. What is the difference between a Tenant, a Management Group and a Subscription?**
Tenant = identity boundary for the organization. Management Group = a container for applying Azure Policy and RBAC across many subscriptions. Subscription = billing and access boundary where resources are actually created. Order: Tenant → Management Groups → Subscriptions → Resource Groups → Resources.

**3. What is a Resource Group?**
A logical container inside a subscription that holds related resources. You can apply RBAC, tags, locks and policies at the resource group level, and deleting the resource group deletes everything inside it. Good practice: one resource group per application + environment (e.g., `rg-youtubeclone-dev`).

**4. What is an Azure Landing Zone?**
A pre-designed, scalable environment setup that covers management groups, subscriptions, networking (hub-spoke), identity, policies, security and monitoring. It ensures every new workload lands in a governed, secure environment instead of being built ad hoc.

**5. Why would a company create multiple subscriptions?**
To separate billing (per project/department), separate environments (dev/test/prod), isolate access, and stay under per-subscription service limits and quotas.

**6. What is Azure Policy and how is it different from RBAC?**
RBAC controls *who* can do *what* (e.g., Contributor on a resource group). Azure Policy controls *what is allowed* regardless of who does it (e.g., "only allow VMs in Central India" or "every resource must have a CostCenter tag").

**7. What are the common built-in RBAC roles in Azure?**
Owner (full access including assigning roles), Contributor (create/manage resources but cannot assign roles), Reader (view only), and User Access Administrator (manage access only).

**8. What is Microsoft Entra ID?**
Microsoft's cloud identity and access management service (formerly Azure Active Directory). It handles users, groups, SSO, MFA, conditional access and app registrations/service principals.

**9. What is a Service Principal vs a Managed Identity?**
A service principal is an identity for an application, used with a client secret or certificate that you must rotate. A managed identity is a service principal managed by Azure for an Azure resource; there are no secrets to store or rotate. Prefer managed identity whenever the workload runs on Azure.

**10. What is the difference between Azure Portal and Azure DevOps?**
Azure Portal (portal.azure.com) is used to create and manage cloud resources like VMs, storage and networks. Azure DevOps (dev.azure.com) is a separate SaaS platform for Boards, Repos, Pipelines, Test Plans and Artifacts. Pipelines in Azure DevOps deploy into resources managed via the Portal.

## Section B: Multi-Cloud Service Mapping

**11. Map compute services across AWS, Azure and GCP.**
EC2 ↔ Azure Virtual Machines ↔ Compute Engine. Auto scaling: Auto Scaling Groups ↔ VM Scale Sets ↔ Managed Instance Groups.

**12. Map object, block and file storage across the three clouds.**
Object: S3 ↔ Blob Storage ↔ Cloud Storage. Block: EBS ↔ Managed Disks ↔ Persistent Disk. File: EFS ↔ Azure Files ↔ Filestore.

**13. What does BLOB stand for, and what are the Azure Blob access tiers?**
Binary Large Object. Access tiers: **Hot** (frequent access), **Cool** (infrequent, minimum 30 days), **Cold** (rare, minimum 90 days), **Archive** (offline, minimum 180 days, must be rehydrated before reading).

**14. What is the difference between block storage and object storage?**
Block storage is a raw disk attached to a VM, with low latency, used for OS and databases. Object storage stores files as objects with metadata in a flat namespace, accessed over HTTP APIs, and is highly scalable and cheap. Use it for backups, media, logs and static websites.

**15. What is the Azure equivalent of AWS VPC, and how does subnetting work?**
Azure VNet. You define an address space (e.g., 10.0.0.0/16) and split it into subnets (e.g., 10.0.1.0/24 for web, 10.0.2.0/24 for app). Unlike AWS, Azure subnets are not tied to a single availability zone; they span the region.

**16. What is a Network Security Group (NSG)?**
A stateful firewall of allow/deny rules (priority, source, destination, port, protocol) that you attach to a subnet or a NIC. It is the Azure equivalent of AWS Security Groups + NACLs combined in one concept.

**17. How do you connect two VNets?**
With **VNet Peering** (low-latency, private connectivity over the Microsoft backbone; works across regions too). For larger setups, use a hub-and-spoke topology, or Azure Virtual WAN.

**18. Map Kubernetes services across clouds, and who manages what in AKS?**
EKS ↔ AKS ↔ GKE. In AKS, Azure manages the control plane (API server, etcd, scheduler) at no extra cost on the Free tier; you manage the node pools, upgrades scheduling, and workloads.

**19. Map serverless services and give a real use case.**
Lambda ↔ Azure Functions ↔ Cloud Functions. Use case: an image uploaded to Blob Storage triggers an Azure Function (Blob trigger / Event Grid) that compresses it and writes a thumbnail to another container.

**20. What is the difference between Azure Queue Storage, Service Bus and Event Grid?**
Queue Storage: simple, cheap queue for large volumes of messages. Service Bus: enterprise messaging with topics/subscriptions, FIFO sessions, dead-lettering, transactions (like SQS + SNS + more). Event Grid: event routing (push-based, reactive) like Amazon EventBridge. Event Hubs: high-throughput streaming, similar to Kafka/Kinesis.

**21. Map relational database services, and when would you choose Azure SQL Database?**
RDS ↔ Azure SQL Database / Azure Database for PostgreSQL & MySQL ↔ Cloud SQL. Choose Azure SQL Database when the app is on the Microsoft stack (.NET, SQL Server) and you want a fully managed PaaS with built-in HA, backups and patching.

**22. Map monitoring services across clouds.**
CloudWatch ↔ Azure Monitor (with Log Analytics workspace + Application Insights) ↔ Cloud Monitoring + Cloud Logging. Many companies add Prometheus + Grafana, Datadog or Splunk on top.

**23. What is a CDN and what is the Azure option?**
A CDN caches static content at edge locations close to users to reduce latency and origin load. AWS has CloudFront, GCP has Cloud CDN, Azure has **Azure Front Door** (global load balancer + CDN + WAF).

**24. Why do companies go multi-cloud?**
Avoid vendor lock-in, use best-of-breed services (e.g., GCP for data/AI, Azure for Microsoft workloads), meet data residency/compliance needs, improve resilience, and handle mergers and acquisitions where teams already use different clouds.

**25. What are the challenges of multi-cloud and how do you handle them?**
Challenges: different IAM models, networking between clouds, inconsistent monitoring, skills gap, cost visibility. Solutions: Terraform for consistent IaC, centralized identity (SSO via Entra ID/Okta), centralized observability (Grafana/Datadog), and a FinOps practice for cost.

## Section C: Azure DevOps Services

**26. What are the five main services in Azure DevOps?**
Boards (work tracking like Jira), Repos (Git repositories), Pipelines (CI/CD), Test Plans (manual/exploratory testing), Artifacts (package feeds like Nexus/JFrog for npm, NuGet, Maven, Python).

**27. What is the work item hierarchy in Azure Boards (Agile process)?**
Epic → Feature → User Story → Task (and Bugs). Epics are large initiatives, Features are deliverable functionality, Stories are user requirements that fit in a sprint, and Tasks are the actual work units.

**28. What is a sprint and how is it planned?**
A sprint is a fixed time-box (typically 2 weeks) in which the team commits to a set of backlog items. During sprint planning, the team picks prioritized items from the backlog based on capacity. Urgent items mid-sprint are handled by the Product Owner/Scrum Master in agreement with the team.

**29. Are Azure DevOps projects public or private?**
Private by default. Public projects are possible only if an organization admin enables the "Allow public projects" policy.

**30. What are branch policies in Azure Repos?**
Rules on protected branches (like `main`): require pull requests, minimum number of reviewers, linked work items, comment resolution, and a successful **build validation** pipeline before merge. They are the Azure equivalent of GitHub branch protection rules.

**31. What branching strategy would you recommend?**
For most teams, **trunk-based development** with short-lived feature branches and PRs into `main`. GitFlow (develop, release, hotfix branches) suits products with scheduled releases. Pick one and enforce it with branch policies.

**32. What is Azure Artifacts used for?**
Hosting private package feeds (npm, NuGet, Maven, Python, Universal Packages) and caching public packages via upstream sources. It's useful for sharing internal libraries across teams and for protecting builds from public registry outages.

## Section D: Azure Pipelines

**33. What is the difference between Classic pipelines and YAML pipelines?**
Classic pipelines are built with the UI editor. YAML pipelines are defined as code (`azure-pipelines.yml`) in the repo, so they are version controlled, reviewed in PRs and reusable via templates. YAML is the industry standard now.

**34. Explain the YAML pipeline hierarchy.**
Pipeline → Stages → Jobs → Steps. Stages are major phases (Build, Test, Deploy-Dev, Deploy-Prod). Each stage has jobs that run on an agent. Each job has steps (tasks or scripts).

**35. What is the difference between Microsoft-hosted and self-hosted agents?**
Microsoft-hosted: managed by Microsoft, fresh VM every run, no maintenance, limited free minutes, no access to private networks by default. Self-hosted: your own VM/container; you can cache dependencies, reach private resources, and install custom tools, but you must patch and scale it. Also: Managed DevOps Pools / VM Scale Set agents for autoscaling.

**36. What is an Agent Pool?**
A group of agents that share configuration. Pipelines target a pool (e.g., `pool: vmImage: ubuntu-latest` or `pool: name: MySelfHostedPool`), and Azure DevOps picks an available agent from it.

**37. How do you trigger a pipeline?**
CI trigger (on push to specific branches/paths), PR trigger (on pull requests), scheduled trigger (cron), pipeline completion trigger (after another pipeline), or manual run.

**38. Write a basic YAML pipeline for an NPM project.**
```yaml
trigger:
  branches:
    include: [main]

pool:
  vmImage: ubuntu-latest

steps:
  - task: NodeTool@0
    inputs:
      versionSpec: '20.x'
  - script: npm ci
    displayName: Install dependencies
  - script: npm run build
    displayName: Build
  - task: PublishPipelineArtifact@1
    inputs:
      targetPath: dist
      artifact: webapp
```

**39. What is a Service Connection?**
A secure, stored connection from Azure DevOps to an external service: an Azure subscription, Docker registry, Kubernetes cluster, GitHub, etc. Best practice for Azure: use **Workload Identity Federation** (OIDC) instead of secrets.

**40. How do you manage secrets in Azure Pipelines?**
Use secret pipeline variables or **Variable Groups linked to Azure Key Vault**. Never hard-code secrets in YAML. Secrets are masked in logs and are not passed to fork PR builds by default.

**41. What are Environments and Approvals in Azure Pipelines?**
An Environment (e.g., `prod`) represents a deployment target. You attach checks to it: manual approvals, business-hours windows, branch control, or Azure Monitor alerts. A deployment job targeting that environment waits until all checks pass.

**42. What are pipeline templates and why use them?**
Reusable YAML files (stage/job/step/variable templates) stored in a shared repo. They enforce standards (security scans, build steps) across many projects and reduce copy-paste. `extends` templates can make certain steps mandatory.

**43. How would you implement a multi-stage CI/CD pipeline for the YouTube Clone (Angular + NestJS + PostgreSQL)?**
Stage 1 – CI: lint, unit tests, build Angular and NestJS, build Docker images, scan images, push to ACR. Stage 2 – Deploy Dev: deploy to dev (AKS / App Service / VM), run DB migrations, smoke tests. Stage 3 – Deploy Prod: approval gate on the `prod` environment, then deploy with a rolling or blue-green strategy. DB credentials come from Key Vault.

**44. How do you speed up slow pipelines?**
Cache dependencies (`Cache@2` task for `node_modules`/npm cache), run jobs in parallel, use path filters so only changed services build, use self-hosted agents with warm caches, and use Docker layer caching.

**45. Pipeline failed with "No hosted parallelism has been purchased or granted". What do you do?**
New organizations don't get free Microsoft-hosted parallel jobs automatically. Either request the free grant via Microsoft's form (takes a few business days), buy a parallel job, or set up a **self-hosted agent** on your own VM, which works immediately.

## Section E: Architecture & Scenario-Based

**46. Your npm build works locally but fails on the agent. How do you troubleshoot?**
Check Node version mismatch (pin it with `NodeTool@0`), use `npm ci` with a committed `package-lock.json`, look for OS differences (case-sensitive paths on Linux agents), missing environment variables, and private registry authentication (`npmAuthenticate@0` task).

**47. How would you deploy a 3-tier app (frontend, backend, DB) on Azure step by step?**
Start simple: all three on one VM to make sure the app runs. Then move the DB to a separate VM and verify connectivity. Then move to Azure Database for PostgreSQL (managed). Finally, containerize frontend/backend and move to App Service or AKS. Put web in a public subnet behind a load balancer / Application Gateway, and backend + DB in private subnets with NSGs.

**48. How do you secure a database in Azure so it's not exposed to the internet?**
Disable public network access, use **Private Endpoints** inside the VNet, restrict with NSGs, store credentials in Key Vault, use Entra ID authentication where supported, and enable encryption and auditing.

**49. What is the difference between Azure Load Balancer, Application Gateway and Front Door?**
Load Balancer: Layer 4 (TCP/UDP), regional. Application Gateway: Layer 7 (HTTP/HTTPS), regional, with path-based routing and WAF. Front Door: Layer 7, global, with CDN, WAF and multi-region failover.

**50. How do you control Azure costs as a learner and in production?**
Learner: one subscription, set **budgets and alerts** in Cost Management, stop/deallocate VMs when not in use, delete resource groups after labs, use small SKUs. Production: tagging for cost allocation, reserved instances/savings plans, autoscaling, right-sizing using Azure Advisor.

**Bonus: Where does Infrastructure as Code fit with Azure DevOps?**
Store Terraform or Bicep code in Azure Repos and run it from Azure Pipelines: `terraform fmt/validate` → `plan` (output saved as artifact, reviewed in the PR) → approval → `apply`. Keep remote state in an Azure Storage Account with state locking, and authenticate with a service connection using workload identity federation.

**Bonus: Azure DevOps vs GitHub Actions – which would you choose?**
Azure DevOps: strong for enterprises needing Boards, Test Plans, Artifacts and fine-grained governance in one place, common in Microsoft-heavy companies. GitHub Actions: best developer experience if code is already on GitHub, huge marketplace, GitHub Advanced Security. Many companies use GitHub for code and Azure Boards for planning; both integrate well.
