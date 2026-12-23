# MLOps Project Deployment on AWS EKS

## Ubuntu + Python + Docker + Docker Hub + Amazon EKS + Kubernetes

This guide walks through deploying the **CloudDevOpsHub MLOPS-Project**
on an Ubuntu EC2 instance (or another Ubuntu machine), building a Docker
image, pushing it to Docker Hub, creating an Amazon EKS cluster, and
deploying the application with Kubernetes.

> **Assumptions** - Ubuntu 22.04/24.04 or a compatible Ubuntu release. -
> AWS account with permission to create EKS and supporting resources. -
> Docker Hub account and repository access. - The project repository
> contains `requirements.txt`, `train.py`, `main.py`, and
> `k8s-deploy.yml`. - Commands are run from a terminal. Replace example
> usernames, regions, and names with your own values.

------------------------------------------------------------------------

## 1. Prepare Ubuntu and install Python tools

Update the package index and install available upgrades:

``` bash
sudo apt update && sudo apt upgrade -y
```

Install Python, pip, virtual environment support, and Git:

``` bash
sudo apt install python3 python3-pip python3-venv git -y
```

Verify the installations:

``` bash
python3 --version
pip3 --version
git --version
```

**Why?** - `python3`: runs the Python application and training script. -
`python3-pip`: installs Python packages. - `python3-venv`: creates an
isolated Python environment. - `git`: downloads the source code from
GitHub.

------------------------------------------------------------------------

## 2. Clone and prepare the MLOps application

Clone the project:

``` bash
git clone https://github.com/CloudDevOpsHub/MLOPS-Project
cd MLOPS-Project
```

Create a virtual environment:

``` bash
python3 -m venv .mlops
```

Activate it:

``` bash
source .mlops/bin/activate
```

Upgrade pip and install project dependencies:

``` bash
pip install --upgrade pip
pip install -r requirements.txt
```

Check the Python environment:

``` bash
which python
python --version
pip list
```

Run model training:

``` bash
python train.py
```

Start the FastAPI application using Uvicorn:

``` bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

Open the Swagger API documentation in a browser:

``` text
http://<SERVER_PUBLIC_IP>:8000/docs
```

If you are running locally, use `http://127.0.0.1:8000/docs`.

> **Important:** `0.0.0.0` tells Uvicorn to listen on all network
> interfaces. It is not the address you normally enter in a browser. For
> remote access, allow TCP port 8000 in the host firewall/security group
> only for trusted source IPs. For production, use a load balancer, TLS,
> authentication, and appropriate network restrictions.

Stop Uvicorn with `Ctrl+C` when you are ready to continue.

------------------------------------------------------------------------

## 3. Install Docker

Update apt and install Docker Engine from Ubuntu's package repository:

``` bash
sudo apt update
sudo apt install -y docker.io
```

Start Docker and enable it at boot:

``` bash
sudo systemctl start docker
sudo systemctl enable docker
```

Add the current user to the Docker group:

``` bash
sudo usermod -aG docker "$USER"
```

Refresh the current shell's group membership:

``` bash
newgrp docker
```

Verify Docker:

``` bash
docker -v
docker info
docker run hello-world
```

> **Security note:** Membership in the `docker` group effectively grants
> root-level control of the host. Add only trusted users. On a shared or
> production server, consider using `sudo docker ...` or a rootless
> Docker setup instead.

------------------------------------------------------------------------

## 4. Install kubectl

Download the latest stable kubectl binary for Linux AMD64:

``` bash
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
```

Make it executable and move it into the PATH:

``` bash
chmod +x kubectl
sudo mv kubectl /usr/local/bin/
```

Verify:

``` bash
kubectl version --client
```

`kubectl` is the command-line client used to communicate with a
Kubernetes cluster.

------------------------------------------------------------------------

## 5. Install AWS CLI v2

Download the AWS CLI installer:

``` bash
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
```

Install unzip if required, extract, and install AWS CLI:

``` bash
sudo apt install -y unzip
unzip awscliv2.zip
sudo ./aws/install
```

Verify:

``` bash
aws --version
```

Optional cleanup after successful installation:

``` bash
rm -rf aws awscliv2.zip
```

------------------------------------------------------------------------

## 6. Install eksctl

Download the Linux AMD64 release archive:

``` bash
curl -sLO https://github.com/weaveworks/eksctl/releases/latest/download/eksctl_Linux_amd64.tar.gz
```

Extract and install:

``` bash
tar -xzf eksctl_Linux_amd64.tar.gz
sudo mv eksctl /usr/local/bin/
```

Verify:

``` bash
eksctl version
```

`eksctl` is a CLI utility that simplifies creating and managing Amazon
EKS clusters.

------------------------------------------------------------------------

## 7. Build the Docker image

Make sure you are inside the project directory, where the `Dockerfile`
is present:

``` bash
cd ~/MLOPS-Project
ls -la
```

Build the image:

``` bash
docker build -t it-career-api .
```

Check the image:

``` bash
docker images
```

The dot (`.`) at the end is the Docker build context. Docker sends files
from the current directory (subject to `.dockerignore`) to the build
process.

------------------------------------------------------------------------

## 8. Log in to Docker Hub, tag, and push

Log in interactively:

``` bash
docker login
```

Tag the local image with your Docker Hub username and repository:

``` bash
docker tag it-career-api <DOCKERHUB_USERNAME>/it-career-api:latest
```

Example, if the Docker Hub username is `vikas4cloud`:

``` bash
docker tag it-career-api vikas4cloud/it-career-api:latest
```

Push the image:

``` bash
docker push vikas4cloud/it-career-api:latest
```

Verify that the repository and image tag are visible in Docker Hub.

> **Security note:** Do not put Docker Hub passwords or access tokens
> directly in shell commands, source code, or Git repositories. Use
> `docker login` interactively or a suitable credential helper. For
> production pipelines, use a scoped access token stored in a secret
> manager.

------------------------------------------------------------------------

## 9. Configure AWS credentials

### Recommended approach

For an EC2 instance, prefer an **IAM role attached to the instance**
with only the permissions needed for the task. This avoids storing
long-lived access keys on the server.

If you must configure access keys for a lab, create an IAM identity with
the minimum required permissions, generate credentials securely, and
configure them:

``` bash
aws configure
```

The CLI prompts for:

``` text
AWS Access Key ID
AWS Secret Access Key
Default region name
Default output format
```

For this example, the region is:

``` text
ap-south-1
```

Verify the identity:

``` bash
aws sts get-caller-identity
```

> Avoid using an IAM user with permanent AdministratorAccess for routine
> work. EKS cluster creation may need several AWS permissions, but use a
> dedicated role/user with scoped permissions and remove temporary
> credentials after the lab. Never share or commit access keys.

------------------------------------------------------------------------

## 10. Create an Amazon EKS cluster

Create a managed node group in `ap-south-1`:

``` bash
eksctl create cluster \
  --name mlops-cluster \
  --region ap-south-1 \
  --nodegroup-name mlops-nodes \
  --node-type t3.medium \
  --nodes 2 \
  --nodes-min 2 \
  --nodes-max 3 \
  --managed
```

This command provisions the EKS control plane and a managed EC2 worker
node group. It can take several minutes and creates billable AWS
resources.

Check the cluster:

``` bash
eksctl get cluster --region ap-south-1
```

Check that kubeconfig is configured:

``` bash
kubectl config current-context
kubectl get nodes
```

If needed, update kubeconfig:

``` bash
aws eks update-kubeconfig --region ap-south-1 --name mlops-cluster
```

------------------------------------------------------------------------

## 11. Deploy the application to Kubernetes

Before applying the manifest, inspect it:

``` bash
cat k8s-deploy.yml
```

Confirm that the Deployment's container image matches the image pushed
to Docker Hub, for example:

``` text
vikas4cloud/it-career-api:latest
```

Apply the Kubernetes manifest:

``` bash
kubectl apply -f k8s-deploy.yml
```

Check resources:

``` bash
kubectl get deployments
kubectl get pods
kubectl get svc
```

Useful additional checks:

``` bash
kubectl get all
kubectl describe deployment <DEPLOYMENT_NAME>
kubectl describe pod <POD_NAME>
kubectl logs <POD_NAME>
kubectl get events --sort-by=.metadata.creationTimestamp
```

If the Service is type `LoadBalancer`, AWS may provision a load
balancer. Wait for its external hostname:

``` bash
kubectl get svc -w
```

Open the application using the load balancer DNS name and the Service
port/path configured in the manifest. For FastAPI documentation, the URL
may look like:

``` text
http://<LOAD_BALANCER_DNS>/docs
```

This depends on the container port, Service port, and application
configuration in `k8s-deploy.yml`.

------------------------------------------------------------------------

## 12. End-to-end deployment flow

``` text
Ubuntu host
   |
   +--> Install Python, Git, Docker, kubectl, AWS CLI, eksctl
   |
   +--> Clone MLOPS-Project
   |
   +--> Create Python virtual environment
   |
   +--> Install requirements and run train.py
   |
   +--> Build Docker image
   |
   +--> Push image to Docker Hub
   |
   +--> Configure AWS identity
   |
   +--> Create Amazon EKS cluster
   |
   +--> kubectl apply -f k8s-deploy.yml
   |
   +--> Kubernetes Deployment --> Pods --> Service --> AWS Load Balancer
```

------------------------------------------------------------------------

## 13. Useful troubleshooting commands

  -----------------------------------------------------------------------------------------------------------
  Problem                             Commands to investigate
  ----------------------------------- -----------------------------------------------------------------------
  Python package installation failure `python --version`, `pip --version`, `pip install -r requirements.txt`

  Docker permission denied            `groups`, `sudo systemctl status docker`, re-login after adding Docker
                                      group

  Docker build failure                `docker build --no-cache -t it-career-api .`

  Docker Hub push denied              `docker login`, `docker image ls`, verify image tag and repository
                                      permissions

  AWS credentials issue               `aws sts get-caller-identity`, `aws configure list`

  EKS access issue                    `aws eks update-kubeconfig --region ap-south-1 --name mlops-cluster`,
                                      `kubectl get nodes`

  Pod not starting                    `kubectl describe pod <POD_NAME>`, `kubectl logs <POD_NAME>`

  Image pull failure                  Check image name/tag, public/private repository access, and
                                      `imagePullSecrets`

  Service has no external IP/hostname `kubectl describe svc <SERVICE_NAME>`, `kubectl get svc -w`

  Application not reachable           Check Service port/targetPort, pod readiness, security/network rules,
                                      and app listening address
  -----------------------------------------------------------------------------------------------------------

### Common Kubernetes states

-   `Pending`: the scheduler cannot yet place the Pod, or
    storage/network setup is pending.
-   `ImagePullBackOff`: Kubernetes cannot pull the container image.
-   `CrashLoopBackOff`: the container repeatedly starts and exits.
-   `Running`: the Pod's containers are running; this alone does not
    guarantee the application is healthy.
-   `Ready`: the configured readiness checks have passed.

------------------------------------------------------------------------

# 14. 30 Scenario-Based Questions and Answers

These questions move from basic Linux and Python operations to Docker,
AWS, EKS, Kubernetes troubleshooting, and production-level thinking.

## Beginner scenarios (1--10)

### 1. Scenario: `python3 --version` works, but `pip3 --version` returns command not found. What will you do?

**Answer:** Install pip and verify it:

``` bash
sudo apt update
sudo apt install -y python3-pip
pip3 --version
```

The Python interpreter and pip package manager can be installed as
separate OS packages.

### 2. Scenario: You cloned the repository, but `cd MLOPS-Project` says the directory does not exist. How will you troubleshoot?

**Answer:** Check the current directory and list its contents:

``` bash
pwd
ls -la
git clone https://github.com/CloudDevOpsHub/MLOPS-Project
ls -la
```

If the repository already exists, check its actual folder name and enter
that directory. If cloning failed, inspect the Git error and verify
repository access and network connectivity.

### 3. Scenario: You run `pip install -r requirements.txt`, but packages are installed globally instead of in `.mlops`. What could be wrong?

**Answer:** The virtual environment may not be activated. Activate it
and confirm which Python and pip are being used:

``` bash
source .mlops/bin/activate
which python
which pip
python -m pip install -r requirements.txt
```

The paths should point inside the `.mlops` directory.

### 4. Scenario: `python train.py` fails with `ModuleNotFoundError`. What will you check?

**Answer:** Confirm that the virtual environment is active and install
the project requirements:

``` bash
source .mlops/bin/activate
python -m pip install -r requirements.txt
python train.py
```

If it still fails, identify the missing module and check whether it is
listed in `requirements.txt` or documented as a separate system
dependency.

### 5. Scenario: Uvicorn starts successfully, but you cannot open `/docs` from your laptop. What are the possible causes?

**Answer:** Check that Uvicorn listens on `0.0.0.0`, that you use the
server's public IP, and that inbound TCP port 8000 is allowed by the
host firewall and cloud security group.

``` bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

Use `http://<SERVER_PUBLIC_IP>:8000/docs`. Do not expose the port
publicly without appropriate access controls.

### 6. Scenario: Docker is installed, but `docker ps` returns permission denied. How will you fix it?

**Answer:** Check Docker service status and group membership:

``` bash
sudo systemctl status docker
sudo usermod -aG docker "$USER"
```

Log out and log back in, or refresh the group in a new shell:

``` bash
newgrp docker
docker ps
```

For a quick diagnostic, `sudo docker ps` can confirm whether it is a
user-permission issue. Remember that Docker group access is highly
privileged.

### 7. Scenario: The Docker service is stopped after a server reboot. How can you make it start automatically?

**Answer:**

``` bash
sudo systemctl enable docker
sudo systemctl start docker
sudo systemctl status docker
```

`enable` configures startup at boot; `start` starts it immediately.

### 8. Scenario: `docker build -t it-career-api .` fails because Docker cannot find a Dockerfile. What will you check?

**Answer:** Verify the current directory and file name:

``` bash
pwd
ls -la
find . -maxdepth 2 -iname 'Dockerfile'
```

Run the build from the directory containing the Dockerfile, or specify
the correct file with `-f` and the appropriate build context.

### 9. Scenario: Your local image exists, but `docker push` says access denied. What will you do?

**Answer:** Log in to Docker Hub, tag the image with the correct
namespace, and push that exact tag:

``` bash
docker login
docker tag it-career-api <DOCKERHUB_USERNAME>/it-career-api:latest
docker push <DOCKERHUB_USERNAME>/it-career-api:latest
```

Also confirm that the repository exists or can be created and that the
account/token has push permission.

### 10. Scenario: `kubectl version --client` works, but `kubectl get nodes` fails. Why?

**Answer:** The client is installed, but it may not be configured to
access a cluster. Check the current context and kubeconfig:

``` bash
kubectl config get-contexts
kubectl config current-context
```

After the EKS cluster is created, update kubeconfig:

``` bash
aws eks update-kubeconfig --region ap-south-1 --name mlops-cluster
kubectl get nodes
```

## Intermediate scenarios (11--20)

### 11. Scenario: `aws --version` works, but `aws sts get-caller-identity` returns `Unable to locate credentials`. What will you do?

**Answer:** Configure an approved AWS identity. On EC2, an attached IAM
role is preferred. For a lab using access keys:

``` bash
aws configure
aws sts get-caller-identity
```

Check the selected profile and region if multiple credentials are
configured. Never paste access keys into chat or commit them to Git.

### 12. Scenario: You created an IAM user, but `eksctl create cluster` fails with `AccessDenied`. What does this mean?

**Answer:** The identity does not have one or more permissions required
by the cluster-creation process. Confirm the caller identity:

``` bash
aws sts get-caller-identity
```

Review the denied action in the error and have an AWS administrator
grant only the required permissions through an approved policy or role.
Avoid solving the problem by permanently attaching unrestricted
AdministratorAccess.

### 13. Scenario: `eksctl create cluster` takes a long time. Is that always a failure?

**Answer:** No. EKS control-plane provisioning, networking, and managed
node-group creation take time. Check progress and AWS resources:

``` bash
eksctl get cluster --region ap-south-1
kubectl get nodes
```

If it fails, inspect the final error and the CloudFormation stacks
created by eksctl before retrying. Avoid launching repeated
cluster-creation commands while the first operation is still running.

### 14. Scenario: EKS cluster creation succeeds, but `kubectl get nodes` shows no nodes. What will you investigate?

**Answer:** Check the managed node group and its status:

``` bash
eksctl get nodegroup --cluster mlops-cluster --region ap-south-1
kubectl get nodes
```

Investigate node-group health, EC2 capacity, subnet IP availability, IAM
role configuration, and networking. A healthy control plane does not
guarantee that worker nodes joined successfully.

### 15. Scenario: Kubernetes Pod status is `ImagePullBackOff`. What is the likely reason?

**Answer:** Kubernetes cannot download the configured image. Check the
image name and tag in the Deployment and inspect Pod events:

``` bash
kubectl describe pod <POD_NAME>
kubectl get deployment <DEPLOYMENT_NAME> -o yaml
```

Verify that the Docker Hub repository is public or configure a
Kubernetes `imagePullSecret` for a private repository. Confirm that the
image tag exists.

### 16. Scenario: You pushed a new image but Kubernetes continues running the old application. Why?

**Answer:** If the Deployment uses the same mutable tag, such as
`latest`, Kubernetes may not detect a new image version. Use unique
version tags such as `v1`, `v2`, or a Git commit SHA and update the
Deployment.

``` bash
kubectl set image deployment/<DEPLOYMENT_NAME> <CONTAINER_NAME>=<DOCKERHUB_USERNAME>/it-career-api:v2
kubectl rollout status deployment/<DEPLOYMENT_NAME>
```

For reliable releases, prefer immutable tags and a controlled rollout.

### 17. Scenario: A Pod is in `CrashLoopBackOff`. How will you find the root cause?

**Answer:** Inspect current and previous container logs, Pod events, and
configuration:

``` bash
kubectl logs <POD_NAME>
kubectl logs <POD_NAME> --previous
kubectl describe pod <POD_NAME>
```

Look for application exceptions, missing environment variables,
incorrect commands, port/configuration errors, failed dependencies, and
resource limits.

### 18. Scenario: `kubectl apply -f k8s-deploy.yml` returns `no such file or directory`. What will you do?

**Answer:** Confirm the current directory and manifest location:

``` bash
pwd
ls -la
find . -name 'k8s-deploy.yml'
```

Run `kubectl apply -f` with the correct relative or absolute path. Also
check the exact file name and capitalization.

### 19. Scenario: Deployment shows `0/2` available replicas. What commands will you use?

**Answer:**

``` bash
kubectl get deployment
kubectl get pods -o wide
kubectl describe deployment <DEPLOYMENT_NAME>
kubectl describe pod <POD_NAME>
kubectl get events --sort-by=.metadata.creationTimestamp
```

These commands help identify scheduling problems, failed image pulls,
readiness probe failures, crashes, and resource constraints.

### 20. Scenario: The Pod is `Running`, but the application is not reachable through the Service. What will you check?

**Answer:** Verify Pod readiness, labels, Service selectors, ports, and
endpoints:

``` bash
kubectl get pods --show-labels
kubectl get svc
kubectl describe svc <SERVICE_NAME>
kubectl get endpoints <SERVICE_NAME>
```

Confirm that `targetPort` matches the port on which the application
listens. A Running Pod may still be unready or not selected by the
Service.

## Advanced scenarios (21--30)

### 21. Scenario: The Service type is `LoadBalancer`, but `EXTERNAL-IP` remains `Pending`. What could be wrong?

**Answer:** AWS may still be provisioning the load balancer, or the
cluster may have a cloud-provider, subnet, IAM, or networking issue.
Inspect the Service events:

``` bash
kubectl describe svc <SERVICE_NAME>
kubectl get svc -w
```

Check subnet tags and AWS load balancer-related events/configuration.
Wait for provisioning before treating it as a failure.

### 22. Scenario: Your application works inside the Pod but not from the public internet. How will you isolate the issue?

**Answer:** Test each layer separately:

``` bash
kubectl get pods -o wide
kubectl get svc
kubectl describe svc <SERVICE_NAME>
kubectl get endpoints <SERVICE_NAME>
kubectl port-forward deployment/<DEPLOYMENT_NAME> 8080:<CONTAINER_PORT>
```

If port-forward works, the application is likely responding inside the
cluster. Then investigate Service selectors/ports, load balancer
provisioning, subnet routing, security groups, network ACLs, and DNS.

### 23. Scenario: A new release causes errors. How can you roll back the Kubernetes Deployment?

**Answer:** Review rollout history and roll back:

``` bash
kubectl rollout history deployment/<DEPLOYMENT_NAME>
kubectl rollout undo deployment/<DEPLOYMENT_NAME>
kubectl rollout status deployment/<DEPLOYMENT_NAME>
```

After rollback, verify Pod health and application behavior. Keep
previous image versions available so the rollback can retrieve the
required image.

### 24. Scenario: The application is receiving more traffic and two replicas are not enough. How can you scale it manually?

**Answer:**

``` bash
kubectl scale deployment/<DEPLOYMENT_NAME> --replicas=4
kubectl get deployment
kubectl get pods
```

For automatic scaling, configure a Horizontal Pod Autoscaler and ensure
resource requests and metrics are configured:

``` bash
kubectl autoscale deployment/<DEPLOYMENT_NAME> --cpu-percent=70 --min=2 --max=6
kubectl get hpa
```

The HPA needs a working metrics pipeline, commonly metrics-server, and
CPU requests should be set for CPU-based utilization scaling.

### 25. Scenario: Pods are frequently restarting because the application runs out of memory. What changes would you consider?

**Answer:** Inspect termination reason and resource usage:

``` bash
kubectl describe pod <POD_NAME>
kubectl top pod
```

Set suitable memory requests and limits in the Deployment, profile the
application, and fix memory leaks or excessive workloads. Increasing the
limit without understanding the cause may only delay the failure.

### 26. Scenario: You need to store an API key or database password for the application. Should you hardcode it in the Dockerfile or Kubernetes YAML?

**Answer:** No. Do not bake secrets into images or commit them to source
control. Use Kubernetes Secrets or, preferably for production on AWS, a
managed secret service such as AWS Secrets Manager with an approved
workload identity/integration. Restrict access, enable encryption, and
rotate credentials. Remember that Kubernetes Secrets require appropriate
RBAC and encryption-at-rest configuration.

### 27. Scenario: You want to deploy a new version without taking the application offline. What Kubernetes features help?

**Answer:** Use a Deployment rolling update with multiple replicas,
readiness probes, and appropriate rollout settings. Kubernetes should
only send Service traffic to ready Pods.

``` bash
kubectl rollout status deployment/<DEPLOYMENT_NAME>
kubectl get pods -w
```

Configure `maxUnavailable` and `maxSurge` based on capacity and
availability requirements. A readiness probe should test whether the
application can actually serve requests.

### 28. Scenario: The application needs to connect to a database, but the database hostname cannot be resolved. What will you investigate?

**Answer:** Check the configured hostname, namespace, and Service
discovery:

``` bash
kubectl get svc -A
kubectl get pods -n kube-system
kubectl exec -it <POD_NAME> -- nslookup <DATABASE_SERVICE_NAME>
```

Verify that the database Service exists, DNS is healthy, and network
policies/security rules allow traffic. For an external database,
validate its DNS name, routing, and access rules.

### 29. Scenario: You need to make the deployment repeatable for a new environment. What would you improve in this workflow?

**Answer:** Automate the build and deployment process using a CI/CD
pipeline. A practical flow is:

1.  Developer pushes code to Git.
2.  CI runs linting and tests.
3.  CI builds a Docker image.
4.  Image is scanned for vulnerabilities.
5.  CI pushes a versioned image to a registry.
6.  CD updates the Kubernetes manifest or Helm release.
7.  Deployment rollout and health checks are verified.

Use separate configuration for dev, staging, and production; store
secrets securely; pin dependencies and image versions; and keep
infrastructure definitions in version control.

### 30. Scenario: Your EKS lab is complete. How will you avoid unnecessary AWS charges?

**Answer:** Delete the cluster and any separately created resources that
are no longer needed:

``` bash
eksctl delete cluster --name mlops-cluster --region ap-south-1
```

Then verify in AWS that associated load balancers, EBS volumes, elastic
IPs, and other resources have been removed. Some resources created
outside eksctl may need separate cleanup. Keep logs or screenshots
required for your lab before deleting resources.

------------------------------------------------------------------------

## 15. Final validation checklist

Use this checklist before calling the deployment complete:

-   [ ] Ubuntu packages updated.
-   [ ] Python, pip, Git, and virtual environment installed.
-   [ ] Project cloned successfully.
-   [ ] Virtual environment activated and requirements installed.
-   [ ] `train.py` completed successfully.
-   [ ] FastAPI application tested at `/docs`.
-   [ ] Docker installed and running.
-   [ ] Docker image built successfully.
-   [ ] Image pushed to the correct Docker Hub repository and tag.
-   [ ] AWS identity verified with `aws sts get-caller-identity`.
-   [ ] EKS cluster and managed node group are healthy.
-   [ ] `kubectl get nodes` shows Ready nodes.
-   [ ] Kubernetes manifest references the correct image.
-   [ ] Deployment and Pods are healthy.
-   [ ] Service has the expected ports and endpoints.
-   [ ] Application is reachable through the configured endpoint.
-   [ ] AWS lab resources are cleaned up when no longer required.

## 16. Important production recommendations

This is a useful learning lab, but before using the same design in
production:

-   Use IAM roles and least-privilege permissions instead of permanent
    admin access keys.
-   Use immutable Docker image tags instead of relying on `latest`.
-   Scan images and dependencies for known vulnerabilities.
-   Add liveness and readiness probes.
-   Set CPU/memory requests and limits.
-   Store secrets in a managed secret store and restrict access.
-   Use HTTPS/TLS and authentication for public APIs.
-   Add logs, metrics, alerts, and deployment rollback procedures.
-   Use infrastructure as code and CI/CD with approval gates.
-   Review AWS costs and remove unused resources.

------------------------------------------------------------------------

**Project repository:** https://github.com/CloudDevOpsHub/MLOPS-Project

**Practice tip:** Run each stage, verify its output, and intentionally
create a small failure in a lab environment. Troubleshooting the failure
is what turns command knowledge into real DevOps experience.
