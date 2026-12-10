# 🗓️ Day-to-Day Activities: Cloud & DevOps Roles

**CloudDevOpsHub · Multi-Cloud + DevOps with AI**

What engineers *actually* do every day in 11 roles: a typical day, the real tickets they get, the commands they type, and how to answer **"Walk me through your day-to-day work"** in an interview.

---

## 📌 Quick Comparison

| # | Role | Main focus | Top 3 tools | Fresher entry? |
|---|------|-----------|-------------|----------------|
| 1 | Linux Engineer | Keep servers healthy, secure, patched | Bash, systemctl, cron | ✅ Yes |
| 2 | AWS Cloud Engineer | Build & run workloads on AWS | EC2, IAM, VPC | ✅ Yes |
| 3 | Cloud Engineer (Multi-cloud) | Run workloads across AWS/Azure/GCP | Console/CLI of each cloud, Terraform | ✅ Yes |
| 4 | Docker / Container Engineer | Package apps into secure, small images | Dockerfile, registries, Trivy | 🟡 With DevOps |
| 5 | Kubernetes Engineer | Run and scale containers in clusters | kubectl, Helm, EKS/AKS/GKE | 🟡 1–2 yrs |
| 6 | Jenkins / CI-CD (Build & Release) Engineer | Pipelines that build, test, deploy | Jenkins, Git, Maven | ✅ Yes |
| 7 | Ansible / Configuration Engineer | Configure many servers the same way | Ansible, YAML, SSH | 🟡 With Linux |
| 8 | Terraform / IaC Engineer | Infrastructure as code | Terraform, Git, cloud CLI | 🟡 1–2 yrs |
| 9 | DevOps Engineer | Glue between Dev and Ops: CI/CD + infra + automation | All of the above | ✅ Yes |
| 10 | Infrastructure Engineer | Network, compute, storage, DR, uptime | VPC, DNS, backups, monitoring | 🟡 With Linux/Cloud |
| 11 | Platform Engineer | Internal "self-service" platform for developers | K8s, Terraform, GitOps, Backstage | 🔴 3+ yrs |

> 💡 **Reality check:** In most Indian companies, one "DevOps Engineer" does parts of roles 1–8. Titles differ, work overlaps. Learn the **tasks**, not just the titles.

---

## ⏰ A Common Daily Rhythm (most roles)

| Time (IST) | What happens |
|-----------|--------------|
| 09:30 | Check alerts, dashboards, overnight job failures, on-call handover |
| 10:00 | Daily stand-up (15 min): yesterday, today, blockers |
| 10:15–13:00 | Tickets: Jira / ServiceNow requests, incidents |
| 14:00–16:30 | Project work: automation, new infra, pipeline improvements |
| 16:30–17:30 | Code reviews / PR reviews, change requests (CRs) for tonight's deployment |
| 17:30–18:30 | Documentation, Confluence updates, handover notes |
| Night / weekend | Planned deployments or patching in change windows; on-call rotation (usually 1 week/month) |

---

## 1. 🐧 Linux Engineer

**Owns:** health, security, and performance of Linux servers (RHEL, Ubuntu, Amazon Linux).

**Daily tasks**
- Check server health: CPU, memory, disk, load average
- Handle tickets: create users, reset passwords, grant `sudo`, fix permissions
- Restart or troubleshoot failed services (nginx, httpd, docker, cron jobs)
- Clean up full disks (old logs, temp files) before they cause an outage
- Apply OS patches in the change window; reboot and verify
- Review `/var/log` for errors and security events (failed SSH logins)
- Write small Bash scripts to automate repeated work

**Real tickets you'll see**
- "Disk is 95% full on `prod-app-03`"
- "Developer can't SSH to the server: Permission denied (publickey)"
- "Website down, nginx not starting after config change"
- "Create user `rahul` with access to `/opt/app` only"
- "Cron backup job didn't run last night"

**Commands you'll type daily**
```bash
df -h; du -sh /var/log/* | sort -h | tail     # disk usage
top / htop; free -m; uptime                    # CPU, memory, load
systemctl status nginx; journalctl -u nginx -n 50
tail -f /var/log/messages                      # or /var/log/syslog
useradd -m rahul; passwd rahul; usermod -aG wheel rahul
chmod 640 file; chown app:app /opt/app -R
ss -tulnp | grep 8080                          # which process uses a port
crontab -l; grep CRON /var/log/syslog
yum update -y   # or: apt update && apt upgrade -y
```

**Weekly / monthly:** patching cycle, user access review, backup restore test, log rotation check, CIS/security hardening.

**Interview answer**
> "My day starts by checking monitoring alerts and disk/CPU dashboards for our ~50 Linux servers. Then I work on tickets: user access, service failures, disk cleanups. I automated our log cleanup with a Bash script + cron, which cut 'disk full' tickets by about 70%. Once a month I handle patching in the weekend change window and verify every service after reboot."

---

## 2. ☁️ AWS Cloud Engineer

**Owns:** AWS resources (EC2, VPC, IAM, S3, RDS, ELB, CloudWatch) and their cost, security, and availability.

**Daily tasks**
- Review CloudWatch alarms and AWS Health Dashboard
- Launch / resize / stop EC2 instances on request
- Manage IAM: users, roles, policies with least privilege
- Configure Security Groups, NACLs, route tables for new apps
- S3 bucket setup: policies, lifecycle rules, encryption
- Check **daily billing** (Cost Explorer) and stop unused resources
- RDS: snapshots, parameter changes, connection issues
- Work with developers on deployment issues ("app can't reach DB")

**Real tickets you'll see**
- "Need a new EC2 (t3.medium) in Mumbai for the QA team"
- "App can't connect to RDS: timeout" → usually a Security Group or subnet issue
- "Give the data team read-only access to bucket `cdh-reports`"
- "AWS bill jumped 40% this month, find out why"
- "CPU alarm on `prod-web` firing every evening"

**Commands you'll type daily**
```bash
aws sts get-caller-identity                    # which account am I in?
aws ec2 describe-instances --filters Name=instance-state-name,Values=running \
  --query "Reservations[].Instances[].[InstanceId,InstanceType,Tags[?Key=='Name']|[0].Value]" --output table
aws ec2 stop-instances --instance-ids i-0abc123
aws s3 ls s3://cdh-reports/ --recursive --human-readable --summarize
aws iam list-attached-role-policies --role-name app-role
aws ce get-cost-and-usage --time-period Start=2026-12-01,End=2026-12-10 \
  --granularity MONTHLY --metrics UnblendedCost --group-by Type=DIMENSION,Key=SERVICE
aws logs tail /aws/lambda/my-func --follow
```

**Weekly / monthly:** cost optimization report, unused EBS/EIP cleanup, IAM access-key rotation, AMI updates, backup/DR checks, Trusted Advisor review.

**Interview answer**
> "I manage our AWS environment in ap-south-1: around 40 EC2 instances, RDS MySQL, S3 and ALBs. Daily I check CloudWatch alarms and Cost Explorer, handle IAM and EC2 requests, and troubleshoot connectivity, mostly Security Group and routing issues. I wrote Boto3 scripts that stop dev instances at night and report unattached volumes, which saved about 25% on our monthly bill."

---

## 3. 🌐 Cloud Engineer (Multi-Cloud)

**Owns:** workloads across AWS, Azure and/or GCP; picks the right service on each cloud and keeps them consistent.

**Daily tasks**
- Monitor resources across clouds (CloudWatch, Azure Monitor, Cloud Monitoring)
- Provision VMs, storage, networks via Terraform (not console clicks)
- Map equivalent services: EC2 ↔ Azure VM ↔ Compute Engine; S3 ↔ Blob ↔ GCS
- Manage identity in each cloud: IAM, Entra ID (Azure AD), GCP IAM
- Cross-cloud networking: VPN / interconnect, DNS
- Cost tracking per cloud; tagging/labeling standards
- Help migrations: on-prem → cloud, or cloud → cloud

**Real tickets you'll see**
- "Client wants the same environment on Azure that we have on AWS"
- "GKE cluster can't pull images from our registry"
- "Set up budgets and alerts on all 3 clouds"
- "Migrate 2 TB of files from S3 to Azure Blob"

**Commands you'll type daily**
```bash
aws ec2 describe-instances --output table
az vm list -o table; az account show
gcloud compute instances list; gcloud config list
terraform plan -var-file=azure.tfvars
azcopy copy "https://<s3-url>" "https://<blob-url>" --recursive
```

**Weekly / monthly:** multi-cloud cost report, security posture review (Security Hub / Defender for Cloud / Security Command Center), DR drills.

**Interview answer**
> "I support workloads on AWS and Azure, with some GCP for analytics. Everything is provisioned through Terraform modules per cloud. Daily I monitor through each cloud's native tools, handle access and network requests, and keep tagging and costs consistent. Recently I helped migrate a file service from S3 to Azure Blob for a client using AzCopy, with zero downtime."

---

## 4. 🐳 Docker / Container Engineer

**Owns:** turning applications into small, secure, reproducible container images.

**Daily tasks**
- Write and optimize Dockerfiles (multi-stage builds, small base images)
- Build, tag and push images to registries (ECR, ACR, GCR/Artifact Registry, Docker Hub)
- Scan images for vulnerabilities (Trivy, Docker Scout) and fix base images
- Debug containers that crash or exit immediately
- Manage `docker-compose` setups for local/dev environments
- Clean up old images and dangling volumes on build servers

**Real tickets you'll see**
- "Image size is 1.8 GB, builds are slow"
- "Container exits with code 137" → OOMKilled, needs more memory or a fix
- "Trivy found 12 CRITICAL CVEs in our base image"
- "App works locally but not in the container: env variable missing"

**Commands you'll type daily**
```bash
docker build -t myapp:1.4.0 .
docker images; docker ps -a
docker logs -f <container>; docker exec -it <container> sh
docker inspect <container> | grep -i oom
docker tag myapp:1.4.0 <acct>.dkr.ecr.ap-south-1.amazonaws.com/myapp:1.4.0
aws ecr get-login-password | docker login --username AWS --password-stdin <registry>
docker push <registry>/myapp:1.4.0
trivy image myapp:1.4.0
docker system prune -af --volumes          # careful: build servers only
```

**Weekly / monthly:** base image updates, registry cleanup/retention policies, image vulnerability report.

**Interview answer**
> "I own our container images. I converted single-stage Dockerfiles to multi-stage builds on distroless/alpine bases, cutting image size from 1.2 GB to about 180 MB. Every image is scanned with Trivy in the pipeline, and builds fail on CRITICAL CVEs. Day to day I debug failing containers using logs, exec and inspect, and maintain our ECR lifecycle policies."

---

## 5. ☸️ Kubernetes Engineer

**Owns:** clusters (EKS/AKS/GKE) and how apps run on them: deployments, scaling, networking, upgrades.

**Daily tasks**
- Check cluster health: nodes, pods, events, resource usage
- Troubleshoot pods: `CrashLoopBackOff`, `ImagePullBackOff`, `Pending`, `OOMKilled`
- Deploy and update apps with Helm charts / manifests
- Configure HPA (autoscaling), resource requests/limits
- Manage Ingress, Services, ConfigMaps, Secrets
- RBAC: namespace access for teams
- Monitor with Prometheus + Grafana; act on alerts

**Real tickets you'll see**
- "Pod stuck in `CrashLoopBackOff` after the latest release"
- "Pods `Pending`: 0/3 nodes available, insufficient CPU"
- "Need a new namespace + access for the payments team"
- "Upgrade EKS from 1.30 to 1.31"
- "Ingress returns 502 for `/api`"

**Commands you'll type daily**
```bash
kubectl get nodes; kubectl top nodes; kubectl top pods -A
kubectl get pods -n payments -o wide
kubectl describe pod <pod> -n payments          # Events at the bottom = the answer
kubectl logs <pod> -n payments --previous       # logs of the crashed container
kubectl get events -n payments --sort-by=.lastTimestamp
kubectl rollout status deploy/api -n payments
kubectl rollout undo deploy/api -n payments     # quick rollback
helm upgrade --install api ./chart -n payments -f values-prod.yaml
kubectl get hpa -n payments
```

**Weekly / monthly:** cluster/node-group upgrades, cost review of node pools, Helm chart updates, certificate expiry checks, backup (Velero) tests.

**Interview answer**
> "I manage 3 EKS clusters (dev, staging, prod) running about 40 microservices. My mornings are cluster health and Grafana alerts; most of my debugging is `describe` + `logs --previous` for crashing pods. I set resource requests/limits and HPA for every service and use Helm for releases. Last quarter I led the EKS version upgrade with a blue-green node group approach and no downtime."

---

## 6. 🔧 Jenkins / CI-CD (Build & Release) Engineer

**Owns:** pipelines that take code from Git → build → test → package → deploy.

**Daily tasks**
- Monitor pipeline failures and fix the broken ones first
- Write/maintain Jenkinsfiles (declarative pipelines), shared libraries
- Manage Jenkins agents (nodes), plugins, credentials
- Branching strategy, tags and release versions in Git
- Coordinate release deployments (dev → QA → staging → prod)
- Integrate quality gates: unit tests, SonarQube, Trivy
- Help developers with merge conflicts and build errors

**Real tickets you'll see**
- "Build failing since morning: `mvn` dependency not found"
- "Jenkins agent offline, all builds queued"
- "Add SonarQube quality gate to the `orders` pipeline"
- "Create release branch `release/2.4` and deploy to staging"
- "Jenkins disk full: workspace cleanup"

**Commands you'll type daily**
```bash
git log --oneline -10; git branch -a; git checkout -b release/2.4
git tag -a v2.4.0 -m "Release 2.4.0" && git push origin v2.4.0
mvn clean package -DskipTests      # reproduce the build locally
# Jenkinsfile basics you'll edit daily:
#   pipeline { agent any; stages { stage('Build'){ steps { sh 'mvn clean package' } } } }
sudo systemctl status jenkins; df -h /var/lib/jenkins
```

**Weekly / monthly:** plugin updates, agent capacity review, pipeline speed improvements, release calendar planning, migrating jobs to GitHub Actions / GitLab CI.

**Interview answer**
> "I maintain around 60 Jenkins pipelines for Java and Node.js services. Every morning I fix failed builds first, because broken pipelines block developers. I converted freestyle jobs to declarative Jenkinsfiles with a shared library, added SonarQube and Trivy gates, and set up distributed agents, which brought average build time from 18 to 7 minutes. I also coordinate weekly releases from QA to production."

---

## 7. ⚙️ Ansible / Configuration Management Engineer

**Owns:** keeping hundreds of servers configured identically using code (playbooks and roles).

**Daily tasks**
- Write and update playbooks and roles (install packages, configs, users)
- Run playbooks against inventories (dev/QA/prod)
- Patch and harden servers at scale
- Fix configuration drift (someone changed a server manually)
- Manage secrets with Ansible Vault
- Maintain dynamic inventory (AWS EC2 plugin)

**Real tickets you'll see**
- "Install and configure nginx + SSL on 30 new web servers"
- "Rotate the `app` user password on all prod servers"
- "Playbook fails on Ubuntu 24.04 but works on RHEL"
- "Apply CIS hardening to all new instances"

**Commands you'll type daily**
```bash
ansible all -i inventory/prod -m ping
ansible-playbook -i inventory/prod site.yml --check --diff   # dry run first!
ansible-playbook -i inventory/prod site.yml --limit web --tags nginx
ansible-vault edit group_vars/prod/vault.yml
ansible-inventory -i aws_ec2.yml --graph
ansible-galaxy init roles/nginx
```

**Weekly / monthly:** monthly patching playbook runs, drift checks, role refactoring, Galaxy collection updates.

**Interview answer**
> "I manage configuration for about 200 Linux servers with Ansible. Every change goes through Git, and I always run with `--check --diff` before applying to prod. I built reusable roles for nginx, Java and hardening, and use the AWS dynamic inventory so new instances are picked up automatically. Monthly patching used to take a full weekend manually; with Ansible it's about 2 hours."

---

## 8. 🏗️ Terraform / IaC Engineer

**Owns:** cloud infrastructure defined as code: modules, state, environments, and safe changes.

**Daily tasks**
- Write and review Terraform modules (VPC, EKS, RDS, IAM)
- Run `plan` and review it carefully before `apply`
- Manage remote state (S3 + DynamoDB lock / Terraform Cloud)
- Handle drift: resources changed outside Terraform
- Import existing resources into Terraform
- Review teammates' infra PRs
- Run Terraform via CI/CD (Atlantis, GitHub Actions)

**Real tickets you'll see**
- "Create a new environment `uat` identical to `staging`"
- "State lock error: someone's apply crashed"
- "Plan shows it will **destroy** the RDS instance!" → stop and investigate
- "Import the manually created S3 bucket into Terraform"

**Commands you'll type daily**
```bash
terraform fmt -recursive && terraform validate
terraform init -backend-config=env/prod.backend
terraform plan -var-file=env/prod.tfvars -out=prod.plan
terraform apply prod.plan
terraform state list; terraform state show aws_instance.web
terraform import aws_s3_bucket.reports cdh-reports
terraform force-unlock <LOCK_ID>          # only when sure nobody is running
terraform workspace list
```

**Weekly / monthly:** provider/module version upgrades, drift detection runs, module documentation, cost estimation (Infracost) on PRs.

**Interview answer**
> "All our AWS infrastructure is in Terraform: reusable modules for VPC, EKS, RDS and IAM, with remote state in S3 and DynamoDB locking. Nobody applies from a laptop; plans run in GitHub Actions on every PR and apply after approval. Day to day I write modules, review plans (especially anything with 'destroy'), fix drift and import legacy resources. I created a module set that spins up a full new environment in about 25 minutes."

---

## 9. 🔄 DevOps Engineer

**Owns:** the whole delivery flow: code → pipeline → infrastructure → production → monitoring. Mix of roles 1–8.

**Daily tasks**
- Check alerts, failed pipelines and production health first thing
- Maintain CI/CD pipelines (Jenkins / GitHub Actions / GitLab / Azure DevOps)
- Build Docker images and deploy to Kubernetes
- Provision and change infra with Terraform; configure with Ansible
- Automate repetitive work with Bash / Python (Boto3)
- Support developers: environments, access, deployment issues
- Participate in incidents and write post-mortems
- Use AI tools (Copilot/ChatGPT/Claude) to write scripts, YAML and troubleshoot faster

**Real tickets you'll see**
- "Deploy release 3.2 to production tonight"
- "QA environment down, testers blocked"
- "Set up CI/CD for the new Python microservice"
- "Production latency spike after deployment: roll back?"
- "Automate SSL certificate renewal"

**Commands you'll type daily**
```bash
git pull && git checkout -b feature/ci-python
docker build -t api:$(git rev-parse --short HEAD) .
kubectl get pods -n prod; kubectl rollout undo deploy/api -n prod
terraform plan; ansible-playbook site.yml --check
aws logs tail /ecs/api --follow
python3 cleanup_unused_resources.py --dry-run
```

**Weekly / monthly:** sprint planning, pipeline improvements, cost optimization, security patching, DR tests, on-call rotation.

**Interview answer**
> "I own CI/CD and infrastructure for 15 microservices. Code goes from GitHub through Jenkins (build, test, SonarQube, Trivy) into Docker images on ECR, and deploys to EKS via Helm. Infra is Terraform, server config is Ansible. My day is a mix of pipeline fixes, developer support, automation, and project work. Recently I cut deployment time from 2 hours of manual steps to a 12-minute automated pipeline with one-click rollback."

---

## 10. 🏢 Infrastructure Engineer

**Owns:** the foundation: compute, network, storage, DNS, backups, disaster recovery, uptime (cloud and/or on-prem).

**Daily tasks**
- Monitor uptime, capacity and network health
- Manage networks: VPCs, subnets, VPN, Direct Connect / ExpressRoute, firewalls, load balancers
- DNS (Route 53 / Azure DNS) and SSL certificates
- Backups and restore tests; DR planning
- Capacity planning: storage growth, compute headroom
- Vendor/hardware coordination (in hybrid setups)
- Security: patching, firewall rules, access reviews

**Real tickets you'll see**
- "Site-to-site VPN to the client office keeps dropping"
- "SSL certificate expires in 5 days on `api.company.com`"
- "Restore yesterday's database backup to a test server"
- "Storage on the file server will be full in 3 weeks"
- "Open port 443 from partner IP range to the API"

**Commands you'll type daily**
```bash
ping / traceroute / mtr api.company.com
dig api.company.com +short; nslookup api.company.com
openssl s_client -connect api.company.com:443 | openssl x509 -noout -dates
curl -I https://api.company.com
aws ec2 describe-vpn-connections --query "VpnConnections[].VgwTelemetry"
aws route53 list-resource-record-sets --hosted-zone-id <ZONE_ID>
```

**Weekly / monthly:** DR drill, backup restore test, capacity report, certificate expiry report, firewall rule audit.

**Interview answer**
> "I'm responsible for our network and core infrastructure across AWS and our data center: VPCs, site-to-site VPNs, DNS, load balancers, backups and DR. Daily I monitor uptime and capacity, handle network and firewall changes, and track certificates. I set up automated cert-expiry alerts and monthly backup-restore tests; in our last DR drill we recovered production in 38 minutes against a 1-hour target."

---

## 11. 🧩 Platform Engineer

**Owns:** an **internal developer platform**, so developers can create environments, deploy and monitor apps themselves ("self-service"), safely.

**Daily tasks**
- Build "golden paths": templates for new services (repo + pipeline + K8s + monitoring)
- Maintain shared Kubernetes platform, GitOps (Argo CD / Flux)
- Write Terraform modules and Helm charts other teams reuse
- Run the developer portal (Backstage) and its plugins
- Policy as code: OPA/Kyverno guardrails (no root containers, mandatory limits)
- Talk to developer teams: what slows them down?
- Measure platform success: lead time, deployment frequency, onboarding time

**Real tickets you'll see**
- "New team needs a service template for Go"
- "Argo CD app is `OutOfSync`"
- "Kyverno policy blocking a deployment: missing resource limits"
- "Developers want preview environments for every PR"

**Commands you'll type daily**
```bash
argocd app list; argocd app sync payments-api
argocd app diff payments-api
kubectl get policyreport -A
helm template ./charts/service -f values.yaml | kubectl apply --dry-run=server -f -
terraform plan   # for shared platform modules
```

**Weekly / monthly:** platform roadmap planning, developer feedback sessions, DORA metrics review, platform upgrades, documentation.

**Interview answer**
> "I work on our internal developer platform. Developers create a new service from a Backstage template that sets up the repo, GitHub Actions pipeline, Helm chart, Argo CD app and Grafana dashboards automatically. Day to day I maintain the shared EKS platform, GitOps, and reusable Terraform/Helm modules, and enforce guardrails with Kyverno. New service onboarding went from about 2 weeks to under 1 hour."

---

## 🚨 Common to ALL roles: On-call & Incidents

1. **Alert fires** (PagerDuty / Opsgenie / Slack / email).
2. **Acknowledge** within SLA (often 5–15 min).
3. **Check what changed:** recent deployment? config change? traffic spike?
4. **Mitigate first:** rollback, restart, scale up. Fix the root cause later.
5. **Communicate** in the incident channel every 15–30 min.
6. **Post-mortem** (blameless): timeline, root cause, action items.

> 🗣️ Interviewers love this line: *"During incidents I focus on restoring service first, then root cause. Every incident gets a blameless post-mortem with action items so it doesn't repeat."*

---

## 📈 Career Path (how these roles connect)

```
Linux Engineer ──► Cloud Engineer (AWS/Multi-cloud) ──► DevOps Engineer ──► Sr. DevOps / SRE
       │                    │                               │
       └──► Infra Engineer  └──► Terraform/IaC Engineer     ├──► Kubernetes Engineer ──► Platform Engineer
                                                            └──► Build & Release (Jenkins/CI-CD)
```

---

## ✅ How to use this as a student

- [ ] Pick **one** target role for your resume headline
- [ ] Practise its "Commands you'll type daily" until you don't need to look them up
- [ ] Prepare your own "Walk me through your day" answer: same structure, **your** project numbers
- [ ] Map each bootcamp project to the "Real tickets" of your target role
- [ ] Add matching keywords from "Daily tasks" to your resume and LinkedIn

*CloudDevOpsHub · Multi-Cloud + DevOps with AI*
