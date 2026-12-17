# 🚀 GitOps Live Demo Guide — React + GitHub Actions + GHCR + Argo CD

**By CloudDevOpsHub** · Vikas Ratnawat (Founder, Microsoft MVP)
🌐 https://www.clouddevopshub.com · 💬 [WhatsApp Community](https://chat.whatsapp.com/DYGv3qlsFS0FAstD3WXEIm)

> Laptop par ek complete **local GitOps pipeline**: code push karo → GitHub Actions image build karke GHCR par push kare → GitOps repo mein image tag update ho → Argo CD khud Kubernetes par deploy kare → app `http://localhost:3000` par live.

---

## 📦 Repositories

| Repo | Role | URL |
|---|---|---|
| `argocd-react-demo` | App code (React + Vite), Dockerfile, CI workflow | https://github.com/CloudDevOpsHub/argocd-react-demo |
| `argocd-gitops` | Desired state: K8s manifests + Argo CD Application | https://github.com/CloudDevOpsHub/argocd-gitops |

```text
argocd-react-demo/                   argocd-gitops/
├── src/App.jsx   ← demo change      ├── argocd/argocd-app.yaml  ← Argo CD Application
├── Dockerfile    ← multi-stage      ├── k8s/deployment.yaml     ← image tag (CI updates)
└── .github/workflows/ci-cd.yml      └── k8s/service.yaml        ← LoadBalancer 3000 → 80
```

---

## 🧭 Architecture Flow

```text
Developer ──git push──▶ argocd-react-demo (master)
                              │
                              ▼
                     GitHub Actions (ci-cd.yml)
                     1. docker build (node:20 → nginx)
                     2. push ghcr.io/clouddevopshub/argocd-react-demo:<sha> + :latest
                     3. checkout argocd-gitops (INFRA_REPO_PAT)
                     4. sed image tag in k8s/deployment.yaml → commit → push
                              │
                              ▼
                     argocd-gitops (desired state in Git)
                              │  Argo CD polls (~3 min) / Refresh
                              ▼
                     Argo CD ──sync──▶ Kubernetes (namespace: demo-app)
                                          │ pulls image from GHCR
                                          ▼
                                   http://localhost:3000
```

---

## ✅ Pre-requisites (demo se pehle check karo)

| Tool | Check command |
|---|---|
| Docker Desktop (Kubernetes enabled) | `kubectl cluster-info` |
| kubectl | `kubectl version --client` |
| Git + Git Bash (Windows) | `git --version` |
| GitHub account (CloudDevOpsHub org access) | – |
| Browser | – |

> 💡 Windows par saare commands **Git Bash** mein chalao (`base64 -d` PowerShell mein nahi chalta).

---

## 🛠️ Step 1 — Kubernetes cluster (Docker Desktop)

1. Docker Desktop → **Settings → Kubernetes → Enable / Create cluster** (single-node, kubeadm).
2. Verify:

```bash
kubectl cluster-info
kubectl get nodes          # STATUS = Ready
kubectl config current-context   # docker-desktop
```

---

## 🛠️ Step 2 — Install Argo CD

```bash
kubectl create namespace argocd
kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl apply --server-side --force-conflicts -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
kubectl wait --for=condition=Ready pods --all -n argocd --timeout=180s
kubectl -n argocd get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d; echo
Expose LoadBalancer from UI of GCP
kubectl get pods -n argocd
```

Expected pods: `argocd-server`, `argocd-repo-server`, `argocd-application-controller`, `argocd-redis`, `argocd-dex-server`, `argocd-applicationset-controller`, `argocd-notifications-controller`.

---

## 🛠️ Step 3 — Argo CD UI login

```bash
# Admin password
kubectl -n argocd get secret argocd-initial-admin-secret \
  -o jsonpath="{.data.password}" | base64 -d; echo

# UI access (ye terminal OPEN rakho)
kubectl port-forward svc/argocd-server -n argocd 8080:443
```

- Open **https://localhost:8080** → certificate warning accept karo
- Username: `admin` · Password: upar wala output

---

## 🔐 Step 4 — Tokens & Secrets

| Secret | Kahan | Kyun |
|---|---|---|
| `GITHUB_TOKEN` | Built-in (auto) | GHCR par image push (`packages: write`) |
| `INFRA_REPO_PAT` | `argocd-react-demo` → Settings → Secrets and variables → Actions | CI ko `argocd-gitops` mein commit/push karna hai |

**Fine-grained PAT banana:**
GitHub → Settings → Developer settings → **Fine-grained tokens** → Generate
- Resource owner: `CloudDevOpsHub`
- Repository access: **Only select repositories → `argocd-gitops`**
- Permissions → **Contents: Read and write**
- Copy token → `argocd-react-demo` repo mein secret `INFRA_REPO_PAT` naam se save karo

> ⚠️ GHCR image name **lowercase** hona chahiye: `ghcr.io/clouddevopshub/...` (workflow mein `tr` se already lowercase hota hai).

---

## 🛠️ Step 5 — Argo CD Application create karo

`argocd-gitops/argocd/argocd-app.yaml` (repoURL **CloudDevOpsHub** wala hona chahiye):

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: demo-react-app
  namespace: argocd
spec:
  project: default
  source:
    repoURL: https://github.com/CloudDevOpsHub/argocd-gitops.git
    targetRevision: HEAD
    path: k8s
  destination:
    server: https://kubernetes.default.svc
    namespace: demo-app
  syncPolicy:
    automated:
      prune: true      # Git se hata = cluster se hata
      selfHeal: true   # manual kubectl change → wapas Git state
    syncOptions:
      - CreateNamespace=true
```

```bash
git clone https://github.com/CloudDevOpsHub/argocd-gitops.git
cd argocd-gitops
kubectl apply -f argocd/argocd-app.yaml
kubectl get applications -n argocd
```

---

## 🛠️ Step 6 — First pipeline run + GHCR public

1. `argocd-react-demo` mein koi bhi change push karo (ya Actions tab → workflow re-run).
2. Pehla run complete hone ke baad: GitHub → CloudDevOpsHub → **Packages → argocd-react-demo → Package settings → Change visibility → Public**.
   (Isse cluster bina `imagePullSecret` ke image pull kar lega.)

---

## 🎬 Step 7 — LIVE DEMO (audience ke saamne)

```bash
git clone https://github.com/CloudDevOpsHub/argocd-react-demo.git
cd argocd-react-demo
```

1. `src/App.jsx` mein heading change karo:
   ```jsx
   This is <span className="grad">ArgoCD Demo v2</span>
   ```
2. Push:
   ```bash
   git add . && git commit -m "demo: v2 heading" && git push origin master
   ```
3. **GitHub Actions tab** dikhao → "Build and Update Infra" run (~1–2 min)
4. **GHCR Packages** dikhao → naya tag = commit SHA
5. **argocd-gitops commits** dikhao → `chore: update react app image to <sha>` (bot commit)
6. **Argo CD UI** → app `OutOfSync` → `Syncing` → `Synced + Healthy` (jaldi ke liye **Refresh** click karo)
7. Verify:
   ```bash
   kubectl get pods -n demo-app -w
   kubectl get svc -n demo-app        # EXTERNAL-IP = localhost, PORT 3000
   kubectl get deploy demo-react-app -n demo-app -o jsonpath='{.spec.template.spec.containers[0].image}'; echo
   ```
8. Browser: **http://localhost:3000** → new heading live 🎉

---

## 🧪 Bonus Demos (wow moments)

**A. Self-heal**
```bash
kubectl scale deploy demo-react-app -n demo-app --replicas=3
# Argo CD turant wapas replicas=1 kar dega (Git = source of truth)
kubectl get pods -n demo-app -w
```

**B. Prune**
```bash
kubectl delete svc demo-react-app -n demo-app
# Argo CD service wapas create kar dega
```

**C. Rollback via Git**
```bash
cd argocd-gitops
git log --oneline -3
git revert HEAD --no-edit && git push
# Argo CD purana image tag deploy karega
```

**D. Argo CD CLI (optional)**
```bash
argocd login localhost:8080 --username admin --insecure
argocd app get demo-react-app
argocd app history demo-react-app
argocd app sync demo-react-app
```

---

## 🩺 Troubleshooting

| Problem | Reason | Fix |
|---|---|---|
| `ImagePullBackOff` | GHCR package private / wrong case | Package → Public; name lowercase |
| Workflow fail at "Checkout cloud infra repo" | `INFRA_REPO_PAT` missing / no access | PAT scope = `argocd-gitops`, Contents R/W |
| `denied: permission_denied` on GHCR push | `packages: write` missing | Workflow `permissions:` check karo |
| Argo CD app `OutOfSync` for long | Wrong `repoURL`/path, polling delay | repoURL = CloudDevOpsHub; **Refresh** click |
| Argo CD watching old repo | `argocd-app.yaml` still has old owner | repoURL update → `kubectl apply` again |
| `EXTERNAL-IP <pending>` | Not Docker Desktop / no LB | `kubectl port-forward svc/demo-react-app -n demo-app 3000:3000` |
| Port 3000 busy | Local dev server running | Stop it ya port-forward use karo |
| UI `localhost:8080` not opening | port-forward terminal band | Command dobara chalao, terminal open rakho |
| `base64: invalid input` | PowerShell use kiya | Git Bash use karo |

---

## 🧹 Cleanup

```bash
kubectl delete -f argocd/argocd-app.yaml
kubectl delete namespace demo-app
kubectl delete namespace argocd
```

---

## 🎯 Interview Questions (students ke liye)

1. GitOps ke 4 principles kya hain? (Declarative, Versioned & immutable, Pulled automatically, Continuously reconciled)
2. Push-based CD (Jenkins `kubectl apply`) vs Pull-based CD (Argo CD) — security difference?
3. App code aur manifests alag repo mein kyun rakhte hain?
4. `prune` aur `selfHeal` kya karte hain?
5. Image tag `latest` ki jagah commit SHA kyun use kiya?
6. `Synced` vs `Healthy` mein difference?
7. Rollback GitOps mein kaise hota hai?
8. Production mein PAT ki jagah kya use karoge? (GitHub App / Argo CD Image Updater)

---

## 🏭 Production Upgrades (next level)

- Helm / Kustomize overlays (dev → stage → prod)
- Argo CD Image Updater (CI ko GitOps repo mein likhne ki zarurat nahi)
- Private GHCR + `imagePullSecret` / Sealed Secrets / External Secrets
- Branch protection + PR-based promotion
- Trivy image scan + Cosign signing in CI
- Argo Rollouts (canary / blue-green)
- Argo CD Notifications → Slack / Teams
- SSO (Dex/OIDC) + RBAC + AppProjects

---

**CloudDevOpsHub** — India's largest Cloud & DevOps community (58,000+ members)
🌐 https://www.clouddevopshub.com · 💬 https://chat.whatsapp.com/DYGv3qlsFS0FAstD3WXEIm
