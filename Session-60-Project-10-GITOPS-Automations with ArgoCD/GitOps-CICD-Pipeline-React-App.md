
------------------------------------------------------------------------------------------------------------------------

# GitOps CI/CD pipeline for a React app

**Aim:** When I change the code and commit, the running app updates automatically.

**Tools:** GitHub, GitHub Actions, GitHub Container Registry (GHCR), Docker, Kubernetes (k3d), Argo CD, Google Cloud Shell.

**Flow:** Code change → GitHub Actions builds an image → image goes to GHCR → new tag is written to the GitOps repo → Argo CD deploys it to Kubernetes.

## Step 1: Fork two repositories

https://github.com/CloudDevOpsHub/argocd-react-demo  
https://github.com/CloudDevOpsHub/argocd-gitops

argocd-react-demo holds the app code, Dockerfile and workflow.  
argocd-gitops holds the Kubernetes and Argo CD files.

## Step 2: Enable GitHub Actions in the Actions tab of argocd-react-demo.

## Step 3: Create a Account token (PAT) why to get the GITHUB Control

Go to Settings → Developer settings → Fine-grained tokens.  
Select only argocd-gitops, with Contents: Read and write.  
Save it in argocd-react-demo as an Actions secret named INFRA_REPO_PAT.

then

Copy the generated token, open argocd-react-demo > Settings > Secrets and variables > Actions, and add a new Repository secret named INFRA_REPO_PAT.

## Step 4: Put your youser name in three files

| File | Change | |
|---|---|---|
| argocd/argocd-app.yaml | repoURL → my gitops repo | line 9 |
| k8s/deployment.yaml | image → ghcr.io/mathur-pranav/... | line 18 |
| .github/workflows/ci-cd.yml | repository: → Mathur-Pranav/argocd-gitops | linne 42 |

## Step 5: Build the image.

I edited src/App.jsx and committed. The workflow ran successfully, and I checked that the package was Public.

## Step 6: Create the cluster in Cloud Shell

```bash
curl -s https://raw.githubusercontent.com/k3d-io/k3d/main/install.sh | bash
k3d cluster create demo -p "3000:3000@loadbalancer"
```

## Step 7: Install Argo CD

```bash
kubectl create namespace argocd
kubectl apply -n argocd --server-side --force-conflicts -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl wait --for=condition=Ready pods --all -n argocd --timeout=300s

kubectl port-forward svc/argocd-server -n argocd 8080:443
kubectl get secret argocd-initial-admin-secret \
  -n argocd \
  -o jsonpath="{.data.password}" | base64 -d
```

## Step 8: Deploy the app

```bash
kubectl apply -f https://raw.githubusercontent.com/clouddevopshub/argocd-gitops/master/argocd/argocd-app.yaml
kubectl get pods -n demo-app
```

## Step 9: Open the app using Web Preview → Change port → 3000.

## Step 10: Test automation.

I changed the heading in App.jsx and committed. After the workflow finished, Argo CD deployed the new version, with no manual deploy command.

**To explain it in a few lines:** "GitHub Actions does CI: it builds and pushes the image. Argo CD does CD: it watches the GitOps repo and makes the cluster match it. This approach is called GitOps, where Git is the single source of truth."

**Difference from the article:** it uses Docker Desktop on a local computer, while I used k3d in Cloud Shell.

**Before the demo:** if Cloud Shell has restarted and the app doesn't open, check k3d cluster list. If demo is listed, run k3d cluster start demo. If it isn't, repeat steps 6 to 8.
