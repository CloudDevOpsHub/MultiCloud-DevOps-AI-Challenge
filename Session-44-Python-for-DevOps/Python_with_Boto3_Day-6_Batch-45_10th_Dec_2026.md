## Key Outcomes

The session introduced Python fundamentals in the context of **DevOps and cloud automation**, with a clear focus on using Python not as a general programming language but as an automation tool for AWS via **Boto3**. Students ran live automation scripts that created IAM users in AWS, demonstrating that their previously configured AWS CLI credentials (from Terraform sessions) enabled seamless Python-to-AWS connectivity without additional setup. The session covered the distinction between scripting and programming, Python's interpreted nature, module/library concepts, and practical use of `pip` for package management. Students were encouraged to explore mini-projects using AI tools (Copilot/ChatGPT) to build UIs and automations independently.

---

## Why Python for DevOps and Cloud Automation

- **Primary intent**: Learn Python strictly for automation and AWS integration — not full-stack programming or software development.
- **Simplicity**: Python requires minimal syntax (e.g., `print("Hello World")` vs. Java's verbose class structure), making it the easiest language for automation scripting.
- **Open source and widely adopted**: Free, open source, and heavily used by companies like Google and Netflix for automation.
- **Ready-made libraries**: No need to write logic from scratch — import pre-built modules for date/time, OS operations, system administration, and AWS integration.
- **PIP package manager**: Python ships with `pip`, allowing instant installation of any additional library (e.g., `pip install boto3`).
- **Career value**: Python knowledge on a resume improves hiring prospects for DevOps and cloud engineers; better salary potential and widely expected in job descriptions.
- **Broad applicability**: Used in machine learning, data science, AI, cybersecurity, web development, and cloud automation — making it a growing, future-proof skill.

---

## Python Fundamentals Covered

### High-Level vs. Low-Level Languages

- **Low-level languages** (e.g., C, C++, Assembly, hexadecimal) are closer to machine code, execute faster, and are used for operating systems and hardware-intensive applications like games.
- **High-level languages** (e.g., Python, Java) are human-readable, easier to write and maintain, but slightly slower in execution due to the abstraction layer.
- Different languages exist because different problems require different tools — Java for mobile/enterprise, C++ for game development, Python for automation and ML.

### Scripting vs. Programming

- **Scripting**: Ready-made commands executed directly, interpreted line by line — no compilation needed. Python falls into this category.
- **Programming**: Code that must be compiled/built into a binary or application (e.g., Java compiles to a `.class` file; compilation errors must be resolved before execution).
- **Python is interpreted**: Executes line by line, no compilation step required, making it faster to write and test.

### Python Version

- **Python 2 is fully outdated** — legacy only; all libraries have migrated.
- **Python 3 is the only version in use** (specifically 3.x, with 3.12+ being current); students should never reference Python 2.
- Python originated around 1980 but gained major traction from version 2 (2000 onwards); version 3 became standard from approximately 2008/2018 onwards.

### Variables and Functions

- **Variable definition**: Assign directly with `=` (e.g., `x = 10`) — no type declaration needed unlike Java.
- **Function definition**: Use the `def` keyword followed by the function name and parentheses.
- **Calling a function**: Use the function name with parentheses (e.g., `countdown(5)`).
- Four common interview questions derived from this: how to define a variable, how to define a function, how to call a function, and the difference between scripting and programming.

### Modules and Libraries

- A **module** is a collection of predefined functions and variables — ready-made logic that can be imported.
- Example: Building a clock from scratch requires writing logic for minutes, AM/PM transitions, and leap-year handling — all error-prone. A ready-made `datetime` module handles this reliably.
- Real-time modules used in DevOps: `sys` (system administration), `os` (operating system operations), `subprocess`, `random`, `datetime`, `calendar`.
- **Import syntax**: `import <library_name>` brings the library into scope; without it, the library's functions are unavailable.

---

## Boto3: Python SDK for AWS Automation

- **Boto3** is a Python library (AWS SDK) that enables Python scripts to interact directly with AWS services — creating, modifying, and deleting resources programmatically.
- It is not a development tool but an **automation and operations tool** used by DevOps and cloud engineers.
- Installation: `pip install boto3` — installs from PyPI via the pip package manager.
- Full AWS service coverage: IAM, EC2, S3, RDS, CloudWatch, Lambda, and more — all accessible via Boto3 with documented code examples on the AWS documentation site.

### How Python Connects to AWS

- Boto3 uses the **AWS CLI credentials** already configured on the local machine (access key + secret key set via `aws configure`).
- Students who had previously run `aws configure` during Terraform sessions were already authenticated — their Python scripts connected to AWS without any additional setup.
- For new setups: install AWS CLI, create an IAM user with appropriate permissions, generate access/secret keys, and run `aws configure`.
- In companies, a **service account** (a dedicated IAM user) is created with specific permissions and reused across multiple automation tools and environments.

---

## Live Automation Demonstrations

### Demo 1: Calculate Age Program

- A ~50-line Python script (`calculate_age.py`) was run using `python calculate_age.py` from the VS Code terminal.
- The program prompted for user name input, then calculated and displayed age in years, months, and days.
- Discussion on logic complexity: calculating days requires handling months of varying lengths (28/29/30/31 days) and **leap years** — a developer must account for all edge cases.
- Key insight: ready-made `datetime` libraries handle this complexity; writing it manually is error-prone and time-consuming.

### Demo 2: Countdown Timer

- A `main.py` countdown timer script was executed; students entered a number (e.g., 5 or 50) and the timer counted down to zero.
- The script used a `def countdown(n):` function with a `while` loop that decremented the value until it reached zero, then printed "Timer Complete."
- No external libraries were imported — pure Python logic demonstrating user-defined functions.
- Students were challenged to use AI tools (Copilot/ChatGPT) to add a **graphical UI** (color-coded, styled) to the stopwatch.

### Demo 3: IAM User Creation via Boto3

- A new file `user.py` was created with the following logic:
    - `import boto3` — loads the AWS SDK library.
    - Creates an IAM client using `boto3.client('iam')`.
    - Calls `create_user(UserName='uttam')` to create a new IAM user.
    - Prints the response object to confirm creation.
- **Result**: IAM user count in the AWS console increased from 20 to 21, confirming successful creation.
- A second script (`replace.py`) created another user (`amit`) — count went from 21 to 22, verifying the automation worked consistently.

### Demo 4: Microservices Email Service Code Review

- A real-world Python microservice (`email_service`) from a Google Cloud microservices project was reviewed.
- The 39-line file had ~15 commented lines, leaving ~24 lines of active code.
- Key observations:
    - Two library imports at the top: `from logger import JSONLogger` — importing a specific class from a parent library.
    - A `def` function defined with `try/except` exception handling for error management.
    - Logic to send email to a client under specific conditions.
- **DevOps role in microservices**: Not writing the code, but managing dependencies (`pip freeze`), setting up virtual environments, and running/deploying the service.

---

## Dependency Management and Virtual Environments

### `pip freeze` and `requirements.txt`

- `pip freeze` captures all currently installed packages and their versions in the active environment.
- Output is redirected to `requirements.txt`: `pip freeze > requirements.txt`.
- `pip install -r requirements.txt` installs all listed dependencies in one command on a new environment.
- In well-maintained projects, developers provide `requirements.txt`; if not, DevOps engineers generate it themselves.

### Virtual Environments (`venv`)

- A **virtual environment** isolates a Python application's dependencies from the system Python installation.
- Created before running any application to ensure clean, reproducible environments.
- Two deployment paths for microservices:
    - **Virtual environment**: Run the service on a single machine in an isolated Python environment.
    - **Docker container**: Package the service as a container (covered in upcoming Docker sessions).

---

## Running Python Programs

- **Check Python version**: `python --version` or `python -V` in the terminal.
- **Enter Python interactive shell**: Type `python` in CMD/terminal; exit with `exit()` or `Ctrl+D`.
- **Run a script**: `python <filename>.py` (e.g., `python calculate_age.py`).
- **VS Code terminal shortcut**: `Ctrl + Shift + ~` opens the integrated terminal.
- **Important**: Run `pip install` commands in **CMD as Administrator**, not inside the Python interactive shell or VS Code's Python interpreter.
- On Mac: use `python3` instead of `python` to invoke Python 3 explicitly.

---

## Real-World Use Cases for Python + Boto3 Automation

- **IAM user bulk creation**: When 10 new employees join simultaneously, a single script creates all IAM users at once instead of manual console clicks.
- **S3 file upload automation**: Class recordings (2–3 GB) are processed locally and automatically uploaded to S3 via a Python automation script.
- **Database backup scheduling**: Automate weekly or 30-day backup cycles for client databases.
- **Cost optimization reporting**: A Python script using Boto3 can query AWS billing/cost data and generate cost reports — students were challenged to build this.
- **OS/database migration**: Changing an EC2 instance type (e.g., T2 to T3) or resizing a database constitutes migration — already performed in Terraform sessions.
- **Monolith to microservices conversion**: Restructuring application architecture is also a form of migration.
- Boto3 can be used across **all AWS services** — IAM, EC2, S3, RDS, CloudWatch, Lambda, CloudFront — with code examples available in AWS documentation.

---

## Comparison: Boto3 vs. Terraform vs. Ansible

- **Terraform**: Best for **infrastructure provisioning** (creating VPCs, EC2 instances, RDS clusters); uses HCL declarative syntax.
- **Ansible**: Best for **server configuration** via SSH — connecting to existing servers and configuring them.
- **Boto3/Python**: Best for **custom automation logic** — when companies want Python-native scripts, when Terraform is not preferred, or when complex conditional logic is needed.
- All three tools can overlap in capability (e.g., all can create IAM users), but each has a primary strength.
- Some companies explicitly prefer Python automation over Terraform for certain workflows.

---

## Action Items

- **All students**: Run at least **5 of the mini-projects** from the provided GitHub repository; two were demonstrated in class today.
- **All students**: Attempt to build a **cost optimization script** using Boto3 and AI assistance to report AWS usage costs.
- **All students**: Use Copilot or ChatGPT to add a **graphical UI** to the countdown timer/stopwatch project and share a screenshot.
- **Students without AWS CLI configured**: Install AWS CLI, create an IAM user with access/secret keys, run `aws configure`, then retry the Boto3 scripts.
- **Students without pip**: Search online for pip installation for their Python version and install it separately if not bundled.
- **All students**: Prepare a **15-minute topic presentation** for the next session — pick any technology covered so far and be ready to explain it.
- **Shankar Bodke**: Prepare a **database overview session** (tentatively scheduled for next week, not tomorrow).

---

## Next Session Plan

- **Revision session**: Cover pending small topics from Terraform, Docker scripting, and automation.
- **Student presentations**: 15-minute slots for students to present and explain topics — builds confidence and interview readiness.
- **Additional Boto3 demos**: Cost optimization script and further AWS service automations will be demonstrated.
- **Prompt engineering**: A dedicated session on writing effective AI prompts is planned for students struggling with AI tool usage.
- **Additional topic vote**: Students are selecting one extra topic from a list including GitHub Actions, GitLab, Kafka, Azure DevOps, Harness, migration strategies, and others — voting remains open for 2–3 days.

---

# Interview Questions & Answers (40)

## Section A: Python for DevOps (Q1–Q6)

**Q1. Why do DevOps and Cloud engineers use Python?**
Python has simple syntax, a huge set of ready-made libraries (`os`, `subprocess`, `boto3`, `requests`), and runs on every OS. It is the default language for automation scripts, AWS Lambda functions, and glue code between tools. Most DevOps job descriptions list Python (or Bash + Python) as a required skill.

**Q2. What is the difference between scripting and programming?**
Scripting means writing short programs that automate tasks and run directly through an interpreter, with no separate build step (Python, Bash, PowerShell). Programming usually means building full applications that are compiled into a binary or package before running (Java, C++, Go). In practice the line is blurry: Python is also used to build full applications. In interviews, frame it as "automation and quick execution" vs "build, compile, ship an application".

**Q3. Is Python interpreted or compiled?**
Python is called an interpreted language because you run the `.py` file directly with no manual compile step. Internally, CPython first compiles the code to **bytecode** (`.pyc` files in `__pycache__`), and the **Python Virtual Machine** then executes that bytecode. Saying "interpreted, but compiled to bytecode under the hood" is a strong answer.

**Q4. What is the difference between high-level and low-level languages?**
Low-level languages (Assembly, C) are close to the hardware: fast, but you manage memory yourself and the code is harder to write. High-level languages (Python, Java) are human-readable and handle memory automatically, at the cost of some speed. For automation, developer speed matters more than execution speed, so Python is a good fit.

**Q5. Python 2 vs Python 3: what should you know?**
Python 2 reached end of life on **1 January 2020** and gets no security fixes. Python 3 was released in 2008. Key differences: `print` is a function (`print("hi")`), strings are Unicode by default, and `5/2` returns `2.5` (use `//` for integer division). Always use Python 3 (3.12+ today).

**Q6. How do you check the Python version and run a script?**
`python --version` (or `python3 --version` on Mac/Linux). Run a script with `python script.py`. `python` on its own opens the interactive shell; leave it with `exit()` or `Ctrl+D` (`Ctrl+Z` then Enter on Windows).

## Section B: Python Basics (Q7–Q14)

**Q7. How do you define a variable in Python?**
Assign it with `=`, e.g. `x = 10` or `region = "ap-south-1"`. Python is **dynamically typed**, so you don't declare the type; it is worked out at runtime. `type(x)` shows the type.

**Q8. How do you define and call a function?**
```python
def countdown(n):
    while n > 0:
        print(n)
        n -= 1
    print("Timer Complete")

countdown(5)   # calling the function
```
`def` defines it; the name with parentheses calls it.

**Q9. What is the difference between a parameter and an argument? What are default arguments?**
A parameter is the name in the function definition (`n`); an argument is the actual value passed (`5`). Default arguments give a fallback value: `def create_user(name, region="ap-south-1"):`.

**Q10. When do you use a `for` loop vs a `while` loop?**
Use `for` to go through a known collection (`for user in users:`). Use `while` to repeat until a condition changes (`while n > 0:`, or polling until an instance is running). In Boto3 scripts you mostly use `for` over API results.

**Q11. Why is `try/except` important in automation scripts?**
Cloud API calls fail for real reasons: missing permissions, the resource already exists, throttling, network issues. `try/except` lets the script handle the error, log it, and continue instead of crashing halfway. `finally` runs cleanup code either way.
```python
try:
    iam.create_user(UserName="uttam")
except iam.exceptions.EntityAlreadyExistsException:
    print("User already exists, skipping")
```

**Q12. Which Python data types matter most for Boto3?**
**Dictionaries** and **lists**. Every Boto3 response is a dict, often holding lists, e.g. `response["Reservations"][0]["Instances"]`. Tuples (fixed values) and sets (unique values) are also useful, e.g. a set of instance IDs.

**Q13. What does `if __name__ == "__main__":` do?**
The code under it runs only when the file is executed directly (`python script.py`), not when the file is imported as a module by another script. It lets the same file work as a runnable script and as a reusable module (for example, imported by a Lambda handler).

**Q14. What is the difference between the Python interactive shell and running a script?**
The interactive shell (REPL) runs one line at a time; it's good for quick tests such as checking a Boto3 response. A script is a saved `.py` file that runs top to bottom and can be version-controlled and scheduled. Use the shell to explore and scripts for automation.

## Section C: Modules, pip and Virtual Environments (Q15–Q22)

**Q15. What is the difference between a module, a package and a library?**
A **module** is a single `.py` file with functions and variables. A **package** is a folder of modules (with `__init__.py`). A **library** is the general term for a collection of packages you install and reuse, like `boto3` or `requests`.

**Q16. What is the difference between `import x` and `from x import y`?**
`import boto3` loads the whole module; you call `boto3.client(...)`. `from datetime import datetime` imports only that name, so you call `datetime.now()` directly. The second form is shorter, but can cause name clashes if overused.

**Q17. Which built-in modules are most used in DevOps?**
`os` (environment variables, file paths), `sys` (arguments, exit codes), `subprocess` (run shell commands), `datetime` (timestamps, backup names), `json` (API payloads), `logging` (proper logs instead of print), `argparse` (command-line flags), `shutil` (copy/move files).

**Q18. What is the difference between `os.system()` and `subprocess`?**
`os.system()` runs a command but only gives you the exit code. `subprocess.run()` lets you capture output, check errors, and avoid shell-injection risks. Always prefer `subprocess.run(["ls", "-l"], capture_output=True, text=True, check=True)`.

**Q19. What is pip, and what are its most-used commands?**
pip is Python's package manager; it installs from PyPI. Commands: `pip install boto3`, `pip install boto3==1.35.0` (specific version), `pip uninstall boto3`, `pip list`, `pip show boto3`, `pip install -r requirements.txt`. Use `python -m pip ...` so pip matches the Python you are running.

**Q20. What do `pip freeze` and `requirements.txt` do?**
`pip freeze` prints every installed package with its exact version. `pip freeze > requirements.txt` saves that list, and `pip install -r requirements.txt` recreates the same environment on another machine, in CI/CD, or in a Docker image. This is how you make Python deployments reproducible.

**Q21. What is a virtual environment, and how do you create one?**
A virtual environment is an isolated folder with its own Python and packages, so project A's dependencies don't clash with project B's.
```bash
python -m venv venv
source venv/bin/activate        # Linux/Mac
venv\Scripts\activate           # Windows
pip install -r requirements.txt
deactivate
```

**Q22. Should you install packages with admin/sudo rights?**
Avoid it. Installing into the system Python with `sudo pip` can break OS tools that depend on it. The best practice is a virtual environment (no admin needed) or `pip install --user`. Admin rights are needed only when installing Python itself or system-wide tools.

## Section D: Boto3 (Q23–Q36)

**Q23. What is Boto3?**
Boto3 is the official AWS SDK for Python. It lets Python code create, read, update and delete AWS resources (EC2, S3, IAM, RDS, Lambda, CloudWatch and more) through AWS APIs. Install it with `pip install boto3`. It is built on top of `botocore`.

**Q24. What is the difference between `boto3.client` and `boto3.resource`?**
`client` is low-level: methods map one-to-one to AWS API calls and return dicts. It covers every service and every new feature. `resource` is a higher-level, object-oriented layer (`s3.Bucket("x").objects.all()`), but AWS has stopped adding features to it. **Use `client` for new code.**

**Q25. How does Boto3 find AWS credentials?**
It checks a chain, in this order:
1. Credentials passed in code (avoid this)
2. Environment variables (`AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_PROFILE`)
3. Shared credentials file `~/.aws/credentials` and config `~/.aws/config` (created by `aws configure`)
4. Container credentials (ECS task role)
5. EC2 instance metadata (IAM role attached to the instance)

**Q26. Why did the Boto3 script work in class without any extra setup?**
Students had already run `aws configure` during the Terraform sessions. That wrote keys to `~/.aws/credentials`, and both Terraform and Boto3 read the same file through the credential chain.

**Q27. What is the best practice for credentials in production?**
Never hardcode keys or commit them to Git. Use **IAM roles**: an instance profile on EC2, an execution role for Lambda, a task role for ECS, IRSA/Pod Identity on EKS, or OIDC for GitHub Actions. Roles provide short-lived credentials that rotate automatically. For humans, use IAM Identity Center (SSO) instead of long-lived access keys.

**Q28. What is a service account in AWS automation?**
A dedicated identity used only by automation, not by a person, with least-privilege permissions. Older setups use an IAM user with access keys; the modern approach is an **IAM role** assumed by the tool (Jenkins, GitHub Actions, Lambda). That gives clear audit trails in CloudTrail and keeps the blast radius small.

**Q29. Write a Boto3 script to create an IAM user.**
```python
import boto3

iam = boto3.client("iam")
response = iam.create_user(UserName="uttam")
print(response["User"]["Arn"])
```

**Q30. What does the `create_user` response contain?**
A dict with a `User` key (UserName, UserId, Arn, Path, CreateDate) and `ResponseMetadata` (RequestId, HTTPStatusCode 200). Print specific fields such as the ARN instead of dumping the whole response.

**Q31. How do you handle errors in Boto3?**
Catch `botocore.exceptions.ClientError` and read the error code, or use the service-specific exceptions:
```python
from botocore.exceptions import ClientError
try:
    iam.create_user(UserName="amit")
except ClientError as e:
    code = e.response["Error"]["Code"]   # e.g. EntityAlreadyExists, AccessDenied
    print(f"Failed: {code}")
```
`NoCredentialsError` means no credentials were found at all.

**Q32. What is pagination in Boto3?**
Most list/describe APIs return results in pages (for example 100 items at a time) with a `NextToken`/`Marker`. If you skip pagination, the script silently misses resources. Use paginators:
```python
for page in iam.get_paginator("list_users").paginate():
    for user in page["Users"]:
        print(user["UserName"])
```

**Q33. What are waiters?**
Built-in helpers that poll until a resource reaches a state, so you don't write your own `while` + `sleep` loop: `ec2.get_waiter("instance_running").wait(InstanceIds=[id])`. Others include `bucket_exists`, `db_instance_available` and `snapshot_completed`.

**Q34. How do regions work in Boto3?**
Pass `region_name` when creating a client: `boto3.client("ec2", region_name="ap-south-1")`. Otherwise Boto3 uses the default region from `~/.aws/config` or `AWS_DEFAULT_REGION`. IAM is global, so the region doesn't matter for it; EC2, RDS and similar services are regional.

**Q35. How do you use different AWS accounts or profiles in Boto3?**
```python
session = boto3.Session(profile_name="prod")
ec2 = session.client("ec2", region_name="ap-south-1")
```
For cross-account automation, call `sts.assume_role()` and build a session from the temporary credentials.

**Q36. How do you safely test a destructive EC2 call?**
Many EC2 APIs accept `DryRun=True`. AWS checks permissions without doing anything, and raises a `DryRunOperation` error if the call would have succeeded. In your own scripts, make report-only the default and require an `--apply` flag plus confirmation before deleting anything.

## Section E: Tools and the DevOps Role (Q37–Q40)

**Q37. Boto3 vs Terraform vs Ansible: when do you use each?**
- **Terraform**: declarative infrastructure provisioning (VPC, EC2, RDS, EKS) with state tracking and plan/apply.
- **Ansible**: configuring servers over SSH (install packages, manage files and services).
- **Boto3**: custom logic and operational tasks such as cost reports, cleanup, scheduled start/stop, bulk operations, and Lambda automations.

**Q38. When would you choose Boto3 over Terraform?**
When the task is an **action or a report**, not long-lived infrastructure: "stop all dev instances at 8 PM", "delete unattached volumes", "email a daily cost report", "rotate keys older than 90 days". Terraform keeps state and expects to own resources; Boto3 has no state, which suits one-time or recurring operational logic with conditions. Don't create the same resources with both tools, or you get drift.

**Q39. What does a DevOps engineer do with a Python microservice written by developers?**
Not write the business logic, but make it run reliably: set up the virtual environment or Dockerfile, manage `requirements.txt`, inject configuration through environment variables and secrets, build the CI/CD pipeline, set up logging and monitoring, and deploy it (EC2, ECS, EKS, Lambda).

**Q40. Virtual environment vs Docker: what's the difference for running a service?**
A venv isolates only Python packages; the OS, system libraries and Python version still come from the host. A Docker container packages everything (OS layer, Python version, dependencies, code) into one image that runs the same everywhere. Use venv for local development and Docker for consistent deployment to Kubernetes/ECS.

---

# Scenario-Based Questions & Answers (20)

**S1. 10 new employees join on Monday. How do you create their IAM users?**
Read names from a CSV, create each user, add them to an IAM group (permissions belong to groups, not users), and skip users that already exist:
```python
import csv, boto3
iam = boto3.client("iam")
with open("new_joiners.csv") as f:
    for row in csv.DictReader(f):
        try:
            iam.create_user(UserName=row["username"], Tags=[{"Key": "Team", "Value": row["team"]}])
            iam.add_user_to_group(GroupName=row["team"], UserName=row["username"])
            print(f"Created {row['username']}")
        except iam.exceptions.EntityAlreadyExistsException:
            print(f"{row['username']} exists, skipped")
```
Better still: use IAM Identity Center (SSO) for human users instead of IAM users.

**S2. Your script works on your laptop, but a teammate gets `ModuleNotFoundError: No module named 'boto3'`. What do you do?**
Their environment doesn't have the dependency. Share a `requirements.txt` (`pip freeze > requirements.txt`) and ask them to create a venv and run `pip install -r requirements.txt`. If boto3 is installed but still not found, they have several Python versions; check with `python -m pip show boto3` and make sure VS Code uses the same interpreter.

**S3. The script fails with `NoCredentialsError: Unable to locate credentials`. How do you fix it?**
Boto3 found nothing in the credential chain. Run `aws configure` (or set `AWS_PROFILE`), then check with `aws sts get-caller-identity`. On EC2 or Lambda, attach an IAM role instead of configuring keys.

**S4. The script fails with `AccessDenied` on `create_user`. How do you troubleshoot?**
1. `aws sts get-caller-identity`: confirm which user/role is actually running the script.
2. Check that identity's policies for `iam:CreateUser`.
3. Look for an explicit Deny, a permission boundary, or an Organizations SCP.
4. Use the IAM Policy Simulator or the CloudTrail event to see the exact denied action.
Fix with least privilege: add only the missing action.

**S5. Your script created resources in the wrong AWS account. How do you prevent this?**
The default profile pointed to another account. Add a guard at the start of every destructive script:
```python
account = boto3.client("sts").get_caller_identity()["Account"]
if account != "123456789012":
    raise SystemExit(f"Wrong account {account}, aborting")
```
Also use named profiles (`--profile dev`) and show the account and region before asking for confirmation.

**S6. `pip install boto3` succeeded, but `import boto3` still fails. Why?**
pip installed into a different Python than the one running the script (common on Windows with several versions, or Mac with `python` vs `python3`). Use `python -m pip install boto3` with the same `python` you run the script with, or work inside an activated venv.

**S7. You need to upload a 3 GB class recording to S3 automatically. How?**
`upload_file` automatically does a multipart, parallel upload for large files:
```python
import boto3
from boto3.s3.transfer import TransferConfig
s3 = boto3.client("s3")
config = TransferConfig(multipart_threshold=100 * 1024**2, max_concurrency=10)
s3.upload_file("class.mp4", "cdh-recordings", "batch-45/day-6.mp4", Config=config,
               ExtraArgs={"StorageClass": "STANDARD_IA"})
```
Add a lifecycle rule to move old recordings to Glacier, and schedule the script with cron or Task Scheduler.

**S8. The manager says "the AWS bill doubled this month, find out why". What is your approach?**
Use the Cost Explorer API (`ce.get_cost_and_usage`) grouped by `SERVICE`, then by `REGION` or `USAGE_TYPE`, to find the spike. Then scan all regions for leftovers: running EC2, idle NAT gateways, unattached EBS volumes, unused Elastic IPs. Prevent a repeat with AWS Budgets alerts and a daily cost report to Slack.

**S9. Dev EC2 instances run 24x7 but are only used 9 AM–8 PM on weekdays. How do you cut the cost?**
Tag them `AutoStop=true`. Write a Lambda in Boto3 that filters by that tag and calls `stop_instances` / `start_instances`. Trigger it with two EventBridge Scheduler cron rules in the Asia/Kolkata timezone. This saves about 65% of the EC2 compute cost for those instances.

**S10. A Boto3 script must run every night on an EC2 server. How do you set it up securely?**
Attach an IAM role (instance profile) with least-privilege permissions; never put keys on the server. Run it from a venv using cron (`0 2 * * * /opt/app/venv/bin/python /opt/app/backup.py >> /var/log/backup.log 2>&1`). Use the `logging` module, and send failures to CloudWatch or SNS. If the script is short, a Lambda + EventBridge is even simpler.

**S11. Your "list all IAM users" script shows 100 users, but the console shows 300. What's wrong?**
The script reads only the first page of results. Use `iam.get_paginator("list_users").paginate()` and loop over every page. This is a very common bug in cleanup and audit scripts, and it means they silently miss resources.

**S12. A script scanning thousands of resources fails with `ThrottlingException`. How do you fix it?**
AWS rate-limits API calls. Configure retries with backoff:
```python
from botocore.config import Config
ec2 = boto3.client("ec2", config=Config(retries={"max_attempts": 10, "mode": "adaptive"}))
```
Also cut down the calls: use filters in the API request instead of fetching everything, batch IDs, and avoid tight loops.

**S13. Developers handed you a Python microservice with no `requirements.txt`. What do you do?**
Get it running in a clean venv, install packages until it starts, then `pip freeze > requirements.txt`. Alternatively, `pipreqs .` generates the list from the imports. Pin versions, commit the file, and use it in the Dockerfile (`RUN pip install -r requirements.txt`) and in CI.

**S14. You need to turn your local Boto3 script into an AWS Lambda function. What changes?**
- Wrap the logic in `def lambda_handler(event, context):`
- Remove profiles and keys: Lambda uses its **execution role**
- Read config from environment variables, not hardcoded values
- Boto3 is already in the Python runtime (package your own version if you need a newer one)
- Use `print`/`logging` (it goes to CloudWatch Logs) and set a suitable timeout

**S15. Your cleanup script must check every AWS region, not just one. How?**
```python
regions = [r["RegionName"] for r in boto3.client("ec2").describe_regions()["Regions"]]
for region in regions:
    ec2 = boto3.client("ec2", region_name=region)
    # describe / cleanup per region
```
Use `ThreadPoolExecutor` to scan regions in parallel and finish faster.

**S16. How do you make sure a cleanup script never deletes production resources by mistake?**
- Report-only by default; delete only with `--apply` plus typed confirmation
- Filter strictly by tags (`Environment=dev`) and refuse to act on `Environment=prod`
- An account ID check at the start (see S5)
- `DryRun=True` for EC2 calls during testing
- A least-privilege role that has no delete permissions in the prod account
- Take snapshots/backups before deleting, and log every action

**S17. The team manages IAM with Terraform, but someone wants a Boto3 script to create users. What is your advice?**
Don't create Terraform-managed resource types with Boto3: Terraform won't know about them (drift), and a later `terraform apply` may conflict. Keep creation in Terraform (add users to the `.tf` code or a CSV read by Terraform). Use Boto3 for reading, reporting, and operational actions such as audits, unused-key reports, and cleanup notifications.

**S18. A student pushed AWS access keys to a public GitHub repo. What are the immediate steps?**
1. **Deactivate and delete the key immediately** in IAM. Bots scan GitHub within minutes.
2. Check CloudTrail for activity by that key (unknown regions, new EC2/IAM users, crypto-mining instances).
3. Remove any resources the attacker created; check billing.
4. Remove the secret from Git history (`git filter-repo` or BFG); deleting the file is not enough.
5. Prevent it in future: `.gitignore`, pre-commit hooks such as `gitleaks`/`git-secrets`, and roles or SSO instead of long-lived keys.

**S19. A client wants a weekly RDS snapshot kept for 30 days. How do you automate it?**
A Boto3 Lambda, run weekly by EventBridge, calls `rds.create_db_snapshot(DBSnapshotIdentifier=f"mydb-{date}", ...)`, then lists manual snapshots and deletes those older than 30 days. In an interview, also mention the managed option: **RDS automated backups** (up to 35 days retention) or an **AWS Backup** plan does this with no code. Choose custom code only when you need custom logic.

**S20. Your script was creating 10 IAM users and crashed after 5. When you re-run it, it fails on the first user. How do you design it better?**
Make the script **idempotent**, so running it twice gives the same result: check whether a resource exists (or catch `EntityAlreadyExists`) and skip it, log each success and failure, and continue after an error instead of stopping. At the end, print a summary (created / skipped / failed) so the re-run only fixes what is missing.
