## Key Outcomes

The session introduced **Shell Scripting** from basics to intermediate-level automation, covering what a shell is, types of shells, how to write and execute scripts, variables, user input, arithmetic operations, loops, functions, and cron-based scheduling. Students wrote and executed their first shell scripts live on Google Cloud VMs running Ubuntu 24.04 LTS. The instructor demonstrated real-world use cases including system monitoring scripts, disk space alerting, log cleanup automation, and service health checks — framing shell scripting as a foundational skill with 10+ years of industry relevance. The session concluded with a preview of Python scripting for the next class and an announcement of an upcoming book release.

---

## What Is Shell and Shell Scripting

**Shell defined:** The shell is the upper-layer component of an operating system that acts as an interpreter between the user/application and the kernel, which in turn communicates with hardware. It accepts user input, talks to the OS/kernel, retrieves hardware resources, and returns output.

**Types of shells covered:**

- **Bash Shell (Bourne Again Shell)** — most common; used by ~98% of companies for automation
- **C Shell (CSH)** — similar to C programming language; used by less than 1% (OS developers only)
- **Korn Shell (KSH)** — more common on Unix; used by less than 5% of companies; considered an advanced Unix shell

**Shell Scripting defined:** A file containing multiple Linux commands written in order and executed sequentially is called a **shell script**. It is the automation of Linux commands — instead of running 100+ commands manually, they are placed in a single file and executed at once.

---

## Environment Setup

- **Platform used:** Google Cloud Platform (GCP) VMs — recommended because not everyone has a heavy local machine, and cloud practice aligns with DevOps career goals.
- **OS:** Ubuntu **24.04 LTS** version specifically recommended; LTS ensures all utilities and commands work correctly.
- **Specs:** 10 GB disk is acceptable; allow network traffic; VM ready in ~30 seconds.
- **Windows alternative:** WSL (Windows Subsystem for Linux) is available and works; Windows 11 includes it by default.
- **Shell verification:** Run `cat /etc/shells` or check `/bin/bash` to confirm available shells on the machine.

---

## Writing and Executing Your First Script

**Basic workflow:**

1. Create a file with `.sh` extension using `vi` (e.g., `vi umesh.sh`)
2. Press `i` for insert mode, write commands, press `Esc`, then `:wq` to save
3. Check permissions with `ls -l` — by default, the owner does **not** have executable permission
4. Grant permission: `chmod +x umesh.sh`
5. Execute: `./umesh.sh`

**Key point on permissions:** Even the root user who creates a file does not automatically get executable permission — this is by design for security. The default file permission is **644** (based on umask value 0022), so executable permission must be explicitly assigned.

**Shebang line (****`#!/bin/bash`****):**

- Appears as a comment to humans (`#` = commented) but tells the machine **which interpreter** to use
- Without it, the system picks the default shell — scripts may still run, but best practice is always to include it
- Especially important when multiple shell types (bash, sh, zsh) are present in the environment

---

## Core Scripting Concepts Demonstrated

### Echo and Print

- `echo` is the Linux equivalent of `print` in Python, `System.out.println` in Java, `printf` in C, or `cout` in C++.
- Used to print strings, variable values, and command outputs to the terminal.

### Variables

- **Define:** `varname="value"` — no spaces around `=`
- **Call:** `$varname` or `${varname}` — the `$` sign signals the shell to retrieve the variable's value
- Variables store values in temporary memory for the duration of the session
- Inside double quotes, you can embed both strings and variable/command calls using `$`
- **Case-sensitive:** `LIMIT` and `limit` are different variables; convention is lowercase for user-defined, uppercase for system/environment variables

### User Input with `read`

- Syntax: `read -p "Enter your email: " email`
- The script **waits** for user input, stores it in the named variable, and uses it downstream
- Demonstrated with a welcome message: user enters email → script prints `Welcome <email>`

### Arithmetic Operations

- Use double parentheses: `sum=$((a + b))`
- Supports: addition, subtraction, multiplication, division
- BODMAS/PEMDAS order applies — brackets evaluated first, then division, multiplication, addition, subtraction
- Example: `a=10`, `b=5`, `sum=$((a+b))` → outputs `15`; `sum=$((a-b))` → outputs `5`

### Logical Operators

- **AND (****`&&`****):** Both conditions must be true for the result to be true
- **OR (****`||`****):** At least one condition must be true

### Functions

- **Define once, reuse multiple times** — unlike variables which hold temporary values, functions encapsulate reusable logic
- Called by function name; can be invoked anywhere in the script after definition
- Difference from variables: variables store values; functions store executable logic

---

## Practical Scripts Demonstrated

### System Monitoring Script (Basic)

Five commands combined into a single executable file:

- `uptime` — system uptime
- `free` — memory usage
- `df -h` — disk space
- `uname -r` — kernel information
- `ps` — running processes

### Beautified Monitoring Script

- Used AI to add `echo "***"` separator lines between command outputs for readability
- Demonstrated that both the plain and beautified versions are functionally equivalent monitoring scripts
- Stars/separators are used in real companies so non-technical managers can read output clearly

### Disk Space Alert Script (with `awk` and `if` condition)

- `df` command checks disk usage
- **`awk`** extracts the 5th column (use percentage) from tabular output — `awk '{print $5}'`
- `if` condition: if percentage > 80%, print alert; else print "OK"
- Real-world relevance: used to alert teams before disk fills up and crashes applications

### For Loop — Process Monitor (3 iterations)

- Variable `TIMES=3` sets iteration count
- Loop runs `ps` command (or any monitoring command) 3 times with a `sleep 3` pause between runs
- After 3 iterations, loop exits and screen clears
- Use case: run a check a fixed number of times rather than infinitely

### While Loop — Job Search Analogy

- Runs **until a condition is met** (e.g., job offer received)
- Contrasted with `for` loop: `for` = fixed iterations; `while` = condition-based, runs indefinitely until satisfied

### User Provisioning Script

- Create a new user: `useradd username`
- Grant sudo/root-level access by editing `/etc/sudoers` file
- Add user entry matching root's access pattern
- Use case: onboarding a new developer who needs full server access

### Log Cleanup Script

- Locate log files older than 7 days using `find` with date filters
- Either **delete** old logs or **move** them to another location (e.g., S3)
- Then delete from source to free disk space
- Scheduled via cron to run every 7 days automatically

### Service Health Check Script

- Uses `systemctl status <service>` to check if a service (e.g., nginx, docker) is running
- If service is down → `systemctl start <service>`
- Scheduled every 30 minutes via cron
- Real-world context: 10 years ago, teams manually restarted services on weekends; this automates that

---

## Cron Job Scheduling

**Purpose:** Schedule scripts to run automatically at specified times without manual intervention.

**Command:** `crontab -e` opens the cron editor

**Cron syntax (5 fields):**

```plaintext
minute  hour  day-of-month  month  day-of-week  /path/to/script.sh
```

- `*` = any/every value for that field
- Example for daily at 10:00 AM: `0 10 * * * /root/s.sh`

**Viewing scheduled jobs:** `crontab -l` lists all cron jobs for the current user; empty output means no jobs scheduled.

**Real-world practice:** In production, commented lines in crontab are removed — only the active schedule line remains for clarity.

**Full path required:** Script path in crontab must be absolute (e.g., `/root/monitor.sh`), not relative.

---

## Real-World Use Cases and Industry Context

The instructor contextualized shell scripting as a **10-year-old skill** that is still relevant for interviews and foundational understanding, even though modern tooling (Prometheus, Grafana, Datadog, Ansible, Kubernetes) has replaced manual scripting in most production environments.

**Scenarios discussed:**

- **System monitoring:** CPU, memory, disk, process monitoring automated via scripts
- **Application monitoring:** Check if application services are running; restart if down
- **Log aggregation and cleanup:** Rotate/archive/delete logs older than N days
- **Process performance monitoring:** Scheduled scripts to capture snapshots
- **Package management:** Automate installs/upgrades across servers
- **Permission management:** Automate user creation and access grants
- **Disk management / File management:** Automate cleanup and archival workflows

**Ansible connection:** Ansible playbooks are the modern equivalent — setup is one-time, but playbooks run repeatedly based on requirements (analogous to college admission being one-time, but coursework ongoing).

**Interview perspective:** Candidates can legitimately reference shell scripting experience from 5–10 years ago in their resumes, framing it as Linux admin automation work. The instructor explicitly noted that scripting experience on older projects is valid and interviewers ask about it to test foundational knowledge.

---

## Key Commands Referenced

|      Command       |               Purpose                |
|--------------------|--------------------------------------|
| `echo`             | Print output to terminal             |
| `chmod +x`         | Grant executable permission          |
| `ls -l`            | Check file permissions               |
| `vi` / `vim`       | Text editor for writing scripts      |
| `df -h`            | Disk space usage                     |
| `free`             | Memory usage                         |
| `uptime`           | System uptime                        |
| `ps`               | Running processes                    |
| `uname -r`         | Kernel version                       |
| `awk '{print $5}'` | Extract specific column from output  |
| `read -p`          | Capture user input                   |
| `crontab -e`       | Edit cron schedule                   |
| `crontab -l`       | List cron jobs                       |
| `systemctl status` | Check service status                 |
| `find`             | Locate files by criteria (age, name) |

---

## Student Practice Exercises

Students were assigned the following hands-on tasks during the session:

1. Write a script that displays **current date and time**, lists **logged-in users** (`w` or `who`), and shows **running processes** (`ps`) — redirect all output to an `info` file using `>>`
2. Write any 3–5 Linux commands into a `.sh` file, grant permission, and execute
3. Replicate the monitoring script with beautification (echo separators)

**Common mistake observed:** Many students missed the output redirection step (`>>`) that appends results to the info file — they wrote the commands but forgot to pipe output to the file.

---

## Announcements and Next Steps

- **Tomorrow's session:** Python scripting — same approach (basics to automation)
- **Next week:** Azure; AI may also be covered
- **Book release:** The instructor has written a DevOps book currently in copyright processing; expected to be available in the first week of January 2026. It will be distributed chapter-by-chapter with exercises to unlock the next chapter, rather than as a full release.
- **PPT uploaded:** Slides available in the same location as session recordings.
- **All shell scripts from the session** will be shared with students for practice.

---

## Open Questions and Clarifications

- **Bracket vs. no bracket in variable calls:** `$varname` vs `${varname}` — without brackets, if the variable was never assigned a value, the shell treats it as null and skips silently; brackets make the reference explicit and are recommended.
- **Visual Studio Code for shell scripting:** Possible with extensions, but not recommended — scripts are written and run directly in the Linux environment; VS Code is only relevant when working on Windows with WSL.
- **Ansible: patching only 10 of 100 servers without editing the playbook:** Use **inventory file grouping** — define a group for the 10 target servers and run the playbook against that group only.
- **Service auto-restart in production:** For VM-based setups, a shell script with `systemctl` checks every N minutes handles it; for containerized/distributed setups, Kubernetes desired-state management handles restarts automatically.


---

# Interview Preparation: 20 Questions and Answers

These questions are based on the Shell Scripting topics covered in this session.

### 1. What is a shell in Linux?
**Answer:** A shell is an interpreter between the user or application and the operating system kernel. It accepts commands, passes them to the OS, and displays the output.

### 2. What is shell scripting?
**Answer:** Shell scripting means writing multiple Linux commands in a file and executing them together. It helps automate repetitive tasks instead of running commands manually one by one.

### 3. What is Bash?
**Answer:** Bash stands for Bourne Again Shell. It is a commonly used Linux shell and is widely used for writing automation scripts.

### 4. What is the purpose of the shebang line?
**Answer:** The shebang tells the operating system which interpreter should execute the script. For example, `#!/bin/bash` tells it to use Bash.

### 5. Why do we use the `.sh` extension?
**Answer:** The `.sh` extension is a naming convention that helps identify a shell script. The extension itself does not make a file executable.

### 6. How do you create and execute a shell script?
**Answer:** Create a file such as `monitor.sh`, add the commands, save it, grant execute permission with `chmod +x monitor.sh`, and run it using `./monitor.sh`.

### 7. Why do we use `chmod +x`?
**Answer:** It adds executable permission to the file so that it can be run as a program. A newly created script may not have executable permission by default.

### 8. What does `ls -l` show?
**Answer:** It displays detailed file information, including permissions, ownership, size, and modification time. It can be used to check whether a script has execute permission.

### 9. How do you define and use a variable in Bash?
**Answer:** Assign a value without spaces around the equals sign, such as `name="Vikas"`, and access it using `$name` or `${name}`.

### 10. Are shell variables case-sensitive?
**Answer:** Yes. `LIMIT` and `limit` are treated as two different variable names.

### 11. How do you take input from a user?
**Answer:** Use the `read` command. For example, `read -p "Enter your email: " email` waits for input and stores it in the `email` variable.

### 12. How do you perform arithmetic in Bash?
**Answer:** Use arithmetic expansion with double parentheses. For example, `sum=$((a + b))` adds the values of `a` and `b`.

### 13. What is the difference between `&&` and `||`?
**Answer:** `&&` represents AND: both conditions or commands must succeed for the next part to run. `||` represents OR: the next part can run when the previous condition or command fails.

### 14. What is a function in shell scripting?
**Answer:** A function is a reusable block of commands. Define the logic once and call the function whenever that logic is needed.

### 15. What is the difference between a variable and a function?
**Answer:** A variable stores a value, while a function stores reusable executable logic.

### 16. What is the difference between a `for` loop and a `while` loop?
**Answer:** A `for` loop is useful when the number of iterations is known or fixed. A `while` loop continues as long as its condition remains true.

### 17. What is the purpose of `awk` in the disk space alert script?
**Answer:** `awk` processes text in columns. In the session's example, `awk '{print $5}'` extracts the fifth column, which contains the disk usage percentage in the `df` output.

### 18. What is cron and why is it used?
**Answer:** Cron is used to schedule commands or scripts to run automatically at specified times. It is useful for recurring monitoring and cleanup tasks.

### 19. What are the five fields in a cron expression?
**Answer:** The fields are minute, hour, day of month, month, and day of week. For example, `0 10 * * *` schedules a task every day at 10:00 AM.

### 20. Why should an absolute path be used in a cron job?
**Answer:** A cron job should use the full path to the script, such as `/root/monitor.sh`, so the scheduled task can locate the file without depending on the current working directory.

---

# Scenario-Based Interview Preparation: 20 Questions and Answers

### 1. You have written a script named `monitor.sh`, but running `./monitor.sh` gives a permission error. What will you do?
**Answer:** Check the permissions using `ls -l monitor.sh`. If execute permission is missing, run `chmod +x monitor.sh` and try `./monitor.sh` again.

### 2. Your shell script contains Bash-specific syntax, but it behaves differently when executed. What will you check?
**Answer:** Check the first line of the script. Add `#!/bin/bash` so the intended Bash interpreter is used, then execute the script again.

### 3. You need to welcome a developer by using their email address as input. How will you do it?
**Answer:** Use `read -p` to collect the email and store it in a variable. Then print a message using that variable.
```bash
#!/bin/bash
read -p "Enter your email: " email
echo "Welcome $email"
```

### 4. You need to add two numbers entered by a user. How can you perform the calculation?
**Answer:** Read both values into variables and use arithmetic expansion.
```bash
#!/bin/bash
read -p "Enter first number: " a
read -p "Enter second number: " b
sum=$((a + b))
echo "Sum: $sum"
```

### 5. A server's disk usage has crossed 80%. You want the script to print an alert. What approach will you use?
**Answer:** Use `df` to read disk usage, `awk` to extract the usage percentage, and an `if` condition to compare it with the threshold. Print an alert when the value is above 80%; otherwise print `OK`. The session demonstrated this approach using `awk '{print $5}'`.

### 6. You want to capture system information three times, with a three-second gap between checks. Which loop will you use?
**Answer:** Use a `for` loop with a fixed count of three iterations. Run the monitoring command in the loop and use `sleep 3` between checks.

### 7. You want a script to keep checking a condition until a job offer is received. Which loop is suitable?
**Answer:** A `while` loop is suitable because it continues while the specified condition remains true. The loop should stop when the condition is no longer true.

### 8. Your team wants a readable system monitoring report containing uptime, memory, disk, kernel, and process information. What will you build?
**Answer:** Create a shell script that runs `uptime`, `free`, `df -h`, `uname -r`, and `ps`. Add `echo` separator lines between sections to make the output easier to read.

### 9. A team member says that the monitoring script is difficult for managers to read. How will you improve it without changing its checks?
**Answer:** Keep the monitoring commands unchanged and add `echo` statements before or after them to print section titles and separator lines. This improves readability without changing the monitoring logic.

### 10. You need to create a report containing the current date and time, logged-in users, and running processes. The report should be saved in an `info` file. What will you do?
**Answer:** Run the relevant commands and append their output to the file using `>>`. The session exercise specifically asked students to use `w` or `who` for logged-in users and `ps` for processes. Remember to redirect each command's output to `info`.

### 11. A developer needs a new Linux account on a server. Which command was discussed for creating the user?
**Answer:** The session discussed `useradd username` to create a user. Any elevated access should be granted carefully and according to the organization's access policy.

### 12. A newly created user needs administrative access. What should you consider?
**Answer:** The session discussed configuring sudo access through `/etc/sudoers`. This file controls privileged access, so changes should be made carefully and follow the organization's access policy.

### 13. Your server has old log files that are more than seven days old. You want to clean them up automatically. What is your approach?
**Answer:** Use `find` with file-age criteria to locate logs older than seven days. Depending on the retention requirement, move them to an archive location or delete them after confirming the correct files have been selected.

### 14. Your team wants to run the log cleanup script every seven days. How will you schedule it?
**Answer:** Open the user's cron editor with `crontab -e` and add a schedule for the script using its absolute path. The schedule should represent the required weekly run.

### 15. An Nginx service is down on a VM. You want a script to check its status and start it if it is not running. What commands or logic will you use?
**Answer:** Use `systemctl status nginx` to check the service. If it is down, use `systemctl start nginx`. The script can be scheduled to perform the check periodically.

### 16. Your team wants the service health check to run every 30 minutes. What will you use?
**Answer:** Use cron to schedule the health-check script every 30 minutes. Put the full script path in the cron entry and verify the schedule with `crontab -l`.

### 17. A cron job works when you run the script manually but does not work on schedule. What basic configuration should you verify?
**Answer:** Check that the cron entry is present with `crontab -l`, that the script path is absolute, and that the script has the required permissions. Also verify that the schedule fields represent the intended time.

### 18. You have 100 servers, but an Ansible playbook should run on only 10 of them. Do you need to edit the playbook?
**Answer:** Not necessarily. As discussed in the session, group the 10 target servers in the Ansible inventory and run the playbook against that inventory group.

### 19. You are managing a VM-based application and want to restart a service if it stops. What approach was discussed?
**Answer:** A shell script can check the service using `systemctl status` and start it using `systemctl start` when required. Cron can run the check periodically. In production, service recovery should also be designed with proper monitoring and operational safeguards.

### 20. Your application runs in Kubernetes rather than directly on a VM. Would you use the same periodic shell-script restart approach?
**Answer:** The session highlighted that Kubernetes handles restarts through its desired-state management. For containerized and distributed applications, Kubernetes is generally the appropriate mechanism instead of relying on a VM-level cron script to restart containers.

---

## Quick Revision: Commands and Concepts to Practise

| Topic | Command / Syntax | Purpose |
|---|---|---|
| Check available shells | `cat /etc/shells` | View shells available on the machine |
| Create a script | `vi monitor.sh` | Create or edit a shell script |
| Check permissions | `ls -l monitor.sh` | View file permissions |
| Add execute permission | `chmod +x monitor.sh` | Make the script executable |
| Run a script | `./monitor.sh` | Execute the script from the current directory |
| Print output | `echo "message"` | Display text or variable values |
| Read input | `read -p "Prompt: " value` | Capture user input |
| Arithmetic | `sum=$((a + b))` | Perform arithmetic |
| Disk usage | `df -h` | Display disk usage in readable units |
| Memory usage | `free -h` | Display memory usage |
| System uptime | `uptime` | Display uptime and load information |
| Kernel version | `uname -r` | Display kernel version |
| Running processes | `ps` | Display process information |
| Extract a column | `awk '{print $5}'` | Print the fifth field |
| Check a service | `systemctl status nginx` | View service status |
| Start a service | `systemctl start nginx` | Start the service |
| Find old files | `find` | Locate files using criteria such as age or name |
| Edit cron jobs | `crontab -e` | Edit scheduled tasks |
| List cron jobs | `crontab -l` | View scheduled tasks |

**Practice tip:** Do not just memorise the answers. Write and execute the scripts on an Ubuntu VM, then explain the purpose of each command and the real-world problem it solves.
