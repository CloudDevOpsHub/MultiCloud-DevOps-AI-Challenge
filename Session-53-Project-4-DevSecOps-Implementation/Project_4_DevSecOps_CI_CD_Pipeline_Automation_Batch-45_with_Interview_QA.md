## Key Outcomes

- **DevSecOps pipeline** was successfully built and deployed end-to-end, integrating security scanning (SonarQube, Trivy) alongside a standard CI/CD flow on a single AWS EC2 instance.
- **SonarQube** (port 9000) and **Jenkins** (port 8080) were both running and integrated via token-based authentication, with the front-end application accessible on port 5000.
- **Trivy** was used to perform manual image vulnerability scanning, producing a detailed report categorizing issues by severity (Critical, High, Medium, Low) with CVE numbers and fix recommendations.
- **GitLeaks** was introduced as a tool to detect accidentally committed secrets, passwords, and PII in code repositories — presented as a pre-commit security gate.
- **Checkov** was identified as the tool for scanning Infrastructure-as-Code (Terraform configurations) for security misconfigurations.
- A job opportunity (work-from-home, OpenShift-related) was shared with the batch, with students encouraged to apply before the 9 PM session.

---

## DevSecOps Concepts Covered

### DevOps vs. DevSecOps

- **DevSecOps** extends standard DevOps by inserting security-related tooling and checks into the CI/CD pipeline — not just development and operations activities.
- The analogy used: just as a plane must pass a security check **before takeoff**, code and images must be scanned **before deployment** to production.
- Key practices in DevSecOps include: code review, version control with branch protection, vulnerability scanning, design review/validation, governance, and compliance recommendations.

### Core Goals

- Deliver software **fast** while ensuring it is **not vulnerable**.
- Implement a **zero-trust approach**: any image pulled from Docker Hub or the internet must be scanned before use; any code taken from external sources must be verified before integration.
- Reduce **manual security costs** by automating with open-source tools.

---

## Security Tools Introduced

### Trivy (Image Scanning)

- **Purpose:** Scans container images for vulnerabilities, outdated packages, and policy compliance issues.
- **How it works:** Trivy is a mature, regularly updated tool; running it against an image name produces a full vulnerability report categorized by severity.
- **Usage:** `trivy image <image-name>` — the tool downloads its vulnerability database and outputs a formatted report with CVE numbers and remediation links.
- **Who fixes issues:** A dedicated security team, or DevOps engineers themselves, can reference the CVE number on the MITRE/NVD website for fix guidance; upgrading to the latest image version resolves ~90% of vulnerabilities.
- **Alternative:** Docker Scout performs a similar function (container image analysis for vulnerabilities and policy compliance) and can be used interchangeably.

### SonarQube (Static Code Analysis)

- **Purpose:** Scans application **source code** for bugs, security vulnerabilities, code smells, coverage gaps, and duplication.
- **Default credentials:** `admin` / `admin` on first login; prompts for a password reset immediately.
- **Key metrics surfaced:** Code coverage percentage, duplication percentage, security hotspots, and issue counts by severity.
- **Who fixes issues:** Purely the **developer** — SonarQube findings are handed back to the development team for remediation.
- **Coverage** = percentage of code tested; **Duplication** = copy-pasted code blocks that inflate maintenance burden.

### GitLeaks (Secret Detection)

- **Purpose:** Scans Git repositories for accidentally committed secrets — passwords, API keys, PII, connection strings.
- **Real-world analogy:** Just as YouTube blocks videos that contain personal information leaks, GitLeaks flags code commits that expose sensitive data.
- **Pre-commit usage:** A `.pre-commit-config.yaml` file placed in the repo causes GitLeaks to run automatically **before** any commit is accepted, failing the commit if secrets are detected.
- **Note:** GitLab also has a built-in credential detection feature that serves a similar purpose natively.

### Checkov (IaC Scanning)

- **Purpose:** Validates Infrastructure-as-Code files (e.g., Terraform) for security misconfigurations and compliance issues.
- **Usage:** Run Checkov against the IaC codebase; it produces a report of findings to act on.

---

## Infrastructure Setup (AWS EC2)

### Instance Configuration

- **OS:** Ubuntu 24.04 (LTS)
- **Instance type:** T2 Large (larger size recommended to avoid slowness; T2/T3 Micro/Small are insufficient for this workload)
- **Storage:** 30 GB (increased from the default 8 GB)
- **Key pair:** RSA `.pem` format

### Security Group — Inbound Ports Opened

| Port |        Purpose         |
|------|------------------------|
|   22 | SSH                    |
|   80 | HTTP                   |
|  443 | HTTPS                  |
|   25 | SMTP                   |
| 3000 | Additional application |
| 5000 | Front-end application  |
| 8080 | Jenkins                |
| 9000 | SonarQube              |

### VM Access

- **Tool:** MobaXterm — SSH session using the public IP, RSA `.pem` key, and username `ubuntu`.
- After connecting, switch to root with `sudo -i` before running scripts.

---

## Installation Process (Scripted)

All installation was handled via pre-written shell scripts cloned from the GitHub repository (`github.com/CloudDevOpsHub` → Three-Tier Application repository).

### Script Execution Order

1. **`chmod +x *.sh`** — Grant execution permission to all shell scripts at once using the wildcard.
2. **Script 1:** Manual Jenkins installation (Java first, then Jenkins LTS).
3. **Script 2 (****`second_docker.sh`****):** Docker installation.
4. **Script 3:** Add the Jenkins/pipeline user to the Docker group (grant Docker write access).
5. **Script 4:** Trivy installation.
6. **Script 5:** Docker Scout installation.
7. **Script 6:** SonarQube deployment via Docker (`docker run -d --name sonar -p 9000:9000 sonarqube:community`).

### Key Commands Reference

- **Git clone:** `git clone <repo-url>` to download project code.
- **SonarQube container:** `docker run -d -p 9000:9000 --name sonar sonarqube:community`
- **Docker login:** `docker login -u <username>` then enter password when prompted.
- **Trivy scan:** `trivy image <full-image-name>`
- **Enter MySQL container:** `docker exec -it <mysql-container> mysql -u root -p` then password `rootpass`

---

## Jenkins Configuration & Integration

### Plugin Installation

Navigate to **Manage Jenkins → Plugins → Available Plugins** and install:

- **SonarQube Scanner**
- **Docker**, **Docker Common**, **Docker Pipeline**, **Docker API**, **Docker Buildstep**
- **Pipeline Stage View**

After selecting all plugins, click **Install** (Jenkins will restart automatically).

### Tool Configuration

Navigate to **Manage Jenkins → Tools → Configure Tools**:

- **SonarQube Scanner:** Name = `sonar-scanner`, version = `7.1.0.4889`, install automatically.
- **Docker:** Name = `docker`, install automatically from `docker.com`, use latest version.

### Credentials Setup

Navigate to **Manage Jenkins → Credentials → Global → Add Credentials**:

1. **Docker Hub credentials:**
    - Type: Username and Password
    - Username: Docker Hub username
    - Password: Docker Hub password
    - ID: `docker` (must match the ID referenced in the pipeline script)
2. **SonarQube token:**
    - Type: Secret Text
    - Secret: Token generated from SonarQube (Administrator → Security → Generate Token, name it `token`)
    - ID: `sonar-token`
    - Description: `sonar-token`

### SonarQube Server Integration

Navigate to **Manage Jenkins → System → Configure System**, scroll to **SonarQube Installations**:

- Name: `sonar`
- Server URL: `http://<public-ip>:9000` (no trailing slash)
- Authentication token: select the `sonar-token` credential created above.

### SonarQube Webhook (Back to Jenkins)

In SonarQube: **Administration → Configuration → Webhooks → Create**:

- Name: `Jenkins`
- URL: `http://<jenkins-public-ip>:8080/sonarqube-webhook/`

---

## Pipeline Execution & Results

### Pipeline Job Setup

- Create a new Jenkins job → type **Pipeline**.
- Paste the raw pipeline script from the GitHub repository (copy the raw file URL content directly into the pipeline definition).
- Click **Save** then **Build Now**.

### Pipeline Stages (Without Trivy)

The initial pipeline ran the following stages: code checkout → SonarQube static analysis → Docker image build → Docker Hub push → Application deployment.

### Pipeline Stages (With Trivy)

An extended pipeline script (provided separately) adds a **Trivy image scan stage** after the Docker image is built, before deployment — the scan report is captured and displayed in the Jenkins console output.

### Application Access

- **Front-end application:** `http://<public-ip>:5000`
- **SonarQube dashboard:** `http://<public-ip>:9000` (login: `admin` / `admin1` after reset)
- **Jenkins dashboard:** `http://<public-ip>:8080`

### Database Verification

- Connect to the MySQL container and use the `devops_exam` database to view quiz/result data submitted by students via the running application.
- Command: `USE devops_exam; SHOW TABLES; SELECT * FROM result;`

---

## Common Troubleshooting Points

- **Pipeline failure at SonarQube stage:** Most commonly caused by a mismatched credential ID — the ID set in Jenkins Credentials (`sonar-token`) must exactly match what is referenced in the pipeline script.
- **SonarQube not accessible on port 9000:** Verify the security group inbound rule for port 9000 is open to `0.0.0.0/0`, and confirm the Docker container is running (`docker ps`).
- **Docker password not visible when typing:** This is expected behavior in terminal; type the password and press Enter — it will work even without visual feedback.
- **Small instance type:** T2/T3 Micro or Small instances will cause pipeline slowness or failures due to insufficient memory/CPU; use T2 Large or equivalent.
- **Externally managed Python environment error (for GitLeaks):** Create a Python virtual environment first, then run GitLeaks commands inside it.
- **SonarQube scanner not appearing in Tools:** Confirm the SonarQube Scanner plugin was installed and Jenkins was restarted.

---

## Real-Time Interview Framing

Vikas coached students on how to position this project experience credibly in interviews:

- **Role title:** "DevSecOps Engineer" working on a three-tier application (frontend, backend, database)
- **Responsibility framing:** "My primary responsibility is to implement and manage the complete CI/CD pipeline integrating security practices across different stages of the SDLC."
- **Tool-specific language:**
    - SonarQube → "used for static code analysis"
    - Trivy → "used in the CI pipeline to automate container image vulnerability scanning"
    - GitLeaks → "used to detect secrets and credentials accidentally committed to Git repositories"
- **Additional credibility signals to mention:**
    - Maintaining DevSecOps configurations and pipeline troubleshooting
    - Writing and maintaining documentation (KTs)
    - Coordinating with development, QA, and infrastructure teams
    - Resolving production-related issues and supporting the support team
- **Key principle:** The tools discussed (Trivy, SonarQube, GitLeaks) are real, production-grade tools — having practiced them gives students genuine talking points; they should speak about them as if used in a real company environment.

---

## Practical Guidance & Best Practices

- **Repeat the CI/CD and DevSecOps pipeline at least 2–3 times** after class to build recall and troubleshooting fluency; students who ran it 5–7 times were highlighted as examples.
- **Golden Image concept:** A "golden image" is one that has been fully scanned and verified vulnerability-free; store it in a trusted registry so teams can pull a known-good base.
- **SonarQube vs. Trivy distinction:** SonarQube scans **source code**; Trivy scans **container images** — these are complementary, not overlapping tools.
- **No single tool covers everything:** Multiple specialized tools are required for comprehensive DevSecOps coverage; there is no single tool that handles all security dimensions.
- **Cost optimization:** Running SonarQube, Trivy, Jenkins, and the application on a **single VM** is acceptable for learning and POC environments; separate VMs would increase cost unnecessarily.
- **Fixing vulnerabilities:** 90% of Trivy-flagged image vulnerabilities can be resolved by upgrading to the latest base image version.
- All commands executed during the session were saved to a **history file** uploaded to the GitHub repository under Batch 45, so students can reference exact commands without rewatching.

---

## Action Items

- **All students** — Re-run the full DevSecOps pipeline 2–3 more times independently on a fresh VM after class.
- **All students** — Explore the SonarQube dashboard (login: `admin`/`admin1`) after class and spend time reading the code analysis findings.
- **All students** — Attempt the GitLeaks setup independently using the provided repository; Vikas will not demo it step-by-step.
- **Interested students** — Apply for the work-from-home OpenShift DevOps job opportunity shared in the WhatsApp group before the 9 PM session.
- **Rizwan** — Write up a one-line description of real-time tooling and practices used at Société Générale to share with the batch for context.
- **All students** — Share troubleshooting findings and solutions in the group so others benefit; note them down as interview talking points.

---

## Interview Questions and Answers (20)

> **Tip:** Do not learn the answers word by word. Run the pipeline 2–3 times, then explain each answer using your own project.

### Q1. What is DevSecOps?

**Answer:** DevSecOps means adding security to every step of DevOps. We do not wait until the end to check security. We scan the code, secrets, images and Terraform files inside the CI/CD pipeline.

**Example:** A plane passes a security check before takeoff. In the same way, our code and images pass a security check before deployment.

### Q2. What is the difference between DevOps and DevSecOps?

**Answer:**

| DevOps | DevSecOps |
|--------|-----------|
| Focus is on fast delivery | Focus is on fast and safe delivery |
| Security is often checked at the end | Security is checked at every stage |
| Build → Test → Deploy | Build → Test → **Scan** → Deploy |

### Q3. What does "Shift Left" mean?

**Answer:** Shift Left means finding problems early. If a developer finds a security issue while writing code, it is easy and cheap to fix. If we find it in production, it is costly and risky.

**Example:** GitLeaks checks for passwords before the commit. This is Shift Left.

### Q4. Explain your DevSecOps project.

**Answer:** I worked on a three-tier application with a frontend, a backend and a MySQL database. I built a Jenkins pipeline on an AWS EC2 server. The flow is:

1. Jenkins takes the code from GitHub.
2. SonarQube scans the source code.
3. Docker builds the image.
4. Trivy scans the image.
5. Jenkins pushes the image to Docker Hub.
6. The application is deployed as containers.

### Q5. What is SonarQube and why do we use it?

**Answer:** SonarQube is a static code analysis tool. It reads the source code without running it. It finds bugs, security issues, code smells, duplicate code and low test coverage. The developer fixes these issues.

### Q6. What is a Quality Gate in SonarQube?

**Answer:** A Quality Gate is a pass or fail rule for code. For example, "new code must have at least 80% coverage and no new issues". If the code does not meet the rule, the gate fails, and we can stop the pipeline.

### Q7. What is the difference between code coverage and code duplication?

**Answer:**

- **Coverage** is how much of the code is tested. Higher is better.
- **Duplication** is how much of the code is copy-pasted. Lower is better, because one bug may need a fix in many places.

SonarQube does not run the tests itself. It reads the coverage report made by the test tool.

### Q8. What is Trivy?

**Answer:** Trivy is an open-source security scanner. We use it mainly to scan Docker images. It checks the OS packages and application libraries, and shows known vulnerabilities with severity, CVE number and fixed version.

```bash
trivy image <image-name>
```

### Q9. What is the difference between SonarQube and Trivy?

**Answer:** SonarQube scans the **source code** that our developers write. Trivy scans the **container image**, which includes the OS packages and libraries. We need both because each one finds different problems.

### Q10. What is a CVE?

**Answer:** CVE means Common Vulnerabilities and Exposures. It is a unique ID for a known security problem, in the format `CVE-year-number`. We search this ID on the NVD or MITRE website to understand the problem and find the fix.

### Q11. How do you stop the pipeline if Trivy finds serious issues?

**Answer:** By default, Trivy only shows the report and the pipeline continues. We use `--exit-code 1` to fail the build.

```bash
trivy image --severity HIGH,CRITICAL --exit-code 1 <image-name>
```

If Trivy finds a High or Critical issue, the stage fails and the image is not deployed.

### Q12. What is GitLeaks?

**Answer:** GitLeaks finds secrets in Git repositories, such as passwords, API keys and tokens. We can run it before a commit and also in the CI pipeline. The pre-commit check stops the secret early. The pipeline check is a backup if a developer skips the first one.

### Q13. How do you set up GitLeaks as a pre-commit check?

**Answer:** I add a `.pre-commit-config.yaml` file to the repo, and then I install the hook.

```yaml
repos:
  - repo: https://github.com/gitleaks/gitleaks
    rev: <release-version>
    hooks:
      - id: gitleaks
```

```bash
pip install pre-commit
pre-commit install
```

Each developer must run `pre-commit install` once. Only adding the file is not enough.

### Q14. What is Checkov?

**Answer:** Checkov scans Infrastructure-as-Code files like Terraform. It finds wrong or unsafe settings before we create the resources.

**Example:** It can warn us if SSH port 22 is open to the whole internet.

```bash
checkov -d .
```

### Q15. How did you connect Jenkins with SonarQube?

**Answer:**

1. Install the SonarQube Scanner plugin in Jenkins.
2. Generate a token in SonarQube.
3. Save the token in Jenkins as **Secret Text** with the ID `sonar-token`.
4. Add the SonarQube server URL in **Manage Jenkins → System**.
5. Add the scanner in **Manage Jenkins → Tools**.
6. Create a webhook in SonarQube that points to Jenkins.

### Q16. Why do we need a webhook from SonarQube to Jenkins?

**Answer:** SonarQube needs some time to process the scan. When it finishes, it uses the webhook to send the Quality Gate result to Jenkins. Jenkins then continues or stops the pipeline.

The URL is `http://<jenkins-ip>:8080/sonarqube-webhook/`. The last slash is important.

### Q17. How do you store passwords safely in Jenkins?

**Answer:** I use Jenkins Credentials. I never write a password in the Jenkinsfile. The pipeline uses only the credential ID, and Jenkins hides the value in the logs. For Docker Hub, an access token is better than the real password. Large companies often use AWS Secrets Manager or HashiCorp Vault.

### Q18. What is a Golden Image?

**Answer:** A Golden Image is an approved base image. It is scanned, updated and stored in a trusted registry. All teams use this image instead of any random image from the internet. We must scan and rebuild it regularly, because new vulnerabilities are found every day.

### Q19. What is the Zero Trust approach?

**Answer:** Zero Trust means "never trust, always verify". We do not trust an image or code only because it is popular. We scan every external image and check every external library before use. We also give each user only the access they need.

### Q20. Who fixes the issues found by these tools?

**Answer:**

| Tool | Finds | Who usually fixes it |
|------|-------|----------------------|
| SonarQube | Code issues | Developer |
| Trivy | Image and package issues | DevOps or security team; developer for app libraries |
| GitLeaks | Secrets in Git | Developer removes it; secret owner changes it |
| Checkov | Terraform issues | DevOps or cloud engineer |

The DevOps engineer runs the tools, shares the reports and follows up until the issues are closed.

---

## Scenario-Based Questions and Answers (20)

### Scenario 1. The pipeline fails at the SonarQube stage with a "401 Unauthorized" error. What will you do?

**Answer:** Error 401 means the login failed, so I check the token.

1. Check that the credential ID in Jenkins is the same as the ID used in the configuration (`sonar-token`).
2. Check that the credential type is Secret Text.
3. Check that the token is not expired or deleted in SonarQube.
4. If needed, generate a new token, update Jenkins and run the build again.

### Scenario 2. SonarQube does not open on port 9000. How will you troubleshoot?

**Answer:** I check from the server to the network.

1. Run `docker ps -a` to see if the container is running.
2. Run `docker logs sonar` to find any error.
3. Run `curl -I http://localhost:9000` on the server.
4. If it works on the server but not in the browser, I check port 9000 in the security group.
5. I also check that I am using the correct public IP.

SonarQube can take a few minutes to start, so I wait before I change anything.

### Scenario 3. The SonarQube container starts and then stops after some time. What can be the reason?

**Answer:** The common reasons are low memory or a low `vm.max_map_count` value. SonarQube uses Elasticsearch, which needs good memory.

```bash
docker logs sonar
free -h
sudo sysctl -w vm.max_map_count=524288
docker start sonar
```

If memory is low, I use a bigger instance like T2 Large. To keep the sysctl value after a reboot, I add it to a file in `/etc/sysctl.d/`.

### Scenario 4. The pipeline waits at the Quality Gate stage and then times out. Why?

**Answer:** Most of the time, the webhook is missing or wrong, so Jenkins does not get the result.

1. Check the webhook URL in SonarQube. It must end with `/sonarqube-webhook/`.
2. Check the last delivery status of the webhook in SonarQube.
3. Check that SonarQube can reach Jenkins on port 8080.
4. Run the pipeline again.

I also add a timeout to this stage so that the build does not wait forever.

### Scenario 5. Jenkins shows "permission denied while trying to connect to the Docker daemon socket". How will you fix it?

**Answer:** The `jenkins` user does not have permission to use Docker. I add it to the Docker group and restart Jenkins.

```bash
sudo usermod -aG docker jenkins
sudo systemctl restart jenkins
```

I do not use `chmod 777` on the Docker socket, because then every user on the server can control Docker. The Docker group also gives root-level power, so only trusted users should be in it.

### Scenario 6. Trivy finds 10 Critical vulnerabilities and the release is today. What will you do?

**Answer:** I do not ignore the report, and I do not block the release without checking.

1. Check which issues have a fixed version.
2. Update the base image and packages, rebuild and scan again.
3. For the remaining issues, check with the security team if our application is really affected.
4. If there is no fix, the security team and manager decide. If they accept the risk, we write it down with an owner and a date.

I share the facts early so that the team has time to decide.

### Scenario 7. Trivy shows a vulnerability, but no fix is available. What will you do?

**Answer:** First, I check if we really need that package. If not, I remove it. I can also use a smaller base image like slim, Alpine or distroless. If we need the package, I ask the security team to review the risk.

If they approve, I add the CVE to the `.trivyignore` file with a comment and a review date. I can also use `--ignore-unfixed` so that the pipeline fails only for issues we can fix.

### Scenario 8. A developer pushed an AWS access key to GitHub. What is your first step?

**Answer:** My first step is to **disable the key in AWS and create a new one if needed**. Deleting it from the code is not enough, because it is still in the Git history and someone may have copied it.

1. Disable the key.
2. Check AWS CloudTrail for any wrong activity.
3. Inform the security team.
4. Remove the key from the code and clean the Git history.
5. Add GitLeaks to pre-commit and to the pipeline.
6. Use IAM roles instead of access keys where possible.

### Scenario 9. GitLeaks blocks a commit, but the value is only a dummy password. What will you do?

**Answer:** This is called a false positive. First, I confirm that the value is really dummy. Then I allow only that value by using a `gitleaks:allow` comment on that line, or a rule in `.gitleaks.toml`. I do not turn off GitLeaks for the full repo.

### Scenario 10. A developer skips the pre-commit check with `git commit --no-verify`. How will you handle this?

**Answer:** Pre-commit runs on the developer's laptop, so it can be skipped. That is why I run GitLeaks in the CI pipeline too. I also use branch protection, so code cannot be merged until the scan passes. I explain the reason to the developer, because the goal is safety and not blame.

### Scenario 11. The pipeline was working yesterday. Today, after stopping and starting the EC2 server, nothing connects. Why?

**Answer:** When we stop and start an EC2 server, the public IP changes. The old IP is still saved in Jenkins and SonarQube.

1. Update the SonarQube server URL in Jenkins.
2. Update the Jenkins URL in the SonarQube webhook.
3. Check that the containers are running with `docker ps -a`.

To avoid this problem, I use an Elastic IP or a domain name.

### Scenario 12. The Jenkins build fails with "no space left on device". What will you do?

**Answer:** I check the disk first and then clean unused Docker data.

```bash
df -h
docker system df
docker image prune -a
docker builder prune
```

Before I run `docker image prune -a`, I check that I do not need the old images for rollback. I do not remove volumes, because they may have database data. For a long-term fix, I keep fewer old builds in Jenkins, increase the EBS volume and set a disk alert.

### Scenario 13. The pipeline is green, but the application does not open on port 5000. How will you check?

**Answer:** A green pipeline means the commands ran. It does not always mean that the application is healthy.

1. Run `docker ps -a` to check the container and port mapping.
2. Run `docker logs <container-name>` to check for errors.
3. Run `curl http://localhost:5000` on the server.
4. Check port 5000 in the security group.
5. Check that the app listens on `0.0.0.0` and not only on `127.0.0.1`.

Later, I add a health check stage after deployment, so the pipeline fails if the app is down.

### Scenario 14. The backend cannot connect to the MySQL container. What will you check?

**Answer:**

1. Check that MySQL is running and ready with `docker logs <mysql-container>`.
2. Check that both containers are on the same Docker network.
3. Check that the backend uses the MySQL container or service name, not `localhost`.
4. Check the username, password and database name.

MySQL often starts slowly. So I add a health check and make the backend wait for it or try again.

### Scenario 15. The MySQL container was deleted and all data is lost. How will you stop this in the future?

**Answer:** The data was inside the container, so it was deleted with the container. I use a Docker volume to keep the data outside.

```bash
docker run -d --name mysql -v mysql_data:/var/lib/mysql --env-file db.env mysql:8.4
```

I also take regular backups, because a volume is not a backup. I keep `db.env` out of Git. For production, I prefer a managed database like AWS RDS.

### Scenario 16. The new version is deployed, but users are getting errors. What will you do?

**Answer:** I first bring the service back, and then I find the cause.

1. Deploy the last working image tag.
2. Check that the application is working again.
3. Read the logs and compare the changes.
4. Fix the issue, test it and deploy again.

This works only if each image has its own tag, such as the build number. If we use only `latest`, rollback is difficult. I also check if the release changed the database, because that may need a separate rollback.

### Scenario 17. The pipeline takes 40 minutes. The team wants it to be faster. What will you do?

**Answer:** I check the stage time in Jenkins and work on the slowest stage first.

1. Use the Docker build cache and a `.dockerignore` file.
2. Use a smaller base image.
3. Keep the Trivy database in a cache so that it does not download every time.
4. Run independent stages in parallel, like GitLeaks and unit tests.
5. Use a bigger server or separate Jenkins agents.

I do not remove security scans to save time. I can run quick scans on each commit and full scans at night.

### Scenario 18. SonarQube shows 500 old issues. The developers say they cannot fix all of them. What will you suggest?

**Answer:** I suggest focusing on **new code** first. We set the Quality Gate only for new code, so the problem does not grow. For the old issues, we fix serious security issues first and then fix a few others in each sprint. This is practical and does not stop the release work.

### Scenario 19. Checkov shows that SSH port 22 is open to `0.0.0.0/0` in Terraform. What will you do?

**Answer:** This means that anyone on the internet can try to connect to the server. I change the Terraform code to allow only the office or VPN IP.

```hcl
ingress {
  from_port   = 22
  to_port     = 22
  protocol    = "tcp"
  cidr_blocks = ["<office-ip>/32"]
}
```

Then I run Checkov and `terraform plan` again before I apply. A better option is AWS Systems Manager Session Manager, because it does not need port 22. Jenkins and SonarQube ports should also not be open to everyone in a real company.

### Scenario 20. Your company wants to move this single-server project to production. What will you change?

**Answer:** One server is good for learning, but not for production. If that server goes down, everything goes down. I will make these changes:

1. Keep Jenkins, SonarQube and the application on separate servers.
2. Run the application on Amazon EKS or ECS with more than one copy.
3. Use AWS RDS for MySQL with backups.
4. Use a private registry like Amazon ECR.
5. Use HTTPS with a load balancer, and keep servers in private subnets.
6. Keep passwords in AWS Secrets Manager.
7. Stop the pipeline when security scans fail.
8. Add monitoring and alerts with Prometheus and Grafana or CloudWatch.
9. Create all infrastructure with Terraform and scan it with Checkov.
