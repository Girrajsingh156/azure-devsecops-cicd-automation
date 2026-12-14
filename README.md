# Azure DevSecOps & CI/CD Pipeline Automation

[![Azure DevOps](https://img.shields.io/badge/Azure%20DevOps-YAML%20Pipelines-0078D7?style=for-the-badge&logo=azuredevops&logoColor=white)](https://azure.microsoft.com/en-us/products/devops/pipelines)
[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-OIDC%20Workflows-2088FF?style=for-the-badge&logo=githubactions&logoColor=white)](https://github.com/features/actions)
[![Security](https://img.shields.io/badge/Security-Checkov%20%7C%20Trivy%20%7C%20Gitleaks-00D2FF?style=for-the-badge)](#security--compliance-gates)
[![FinOps](https://img.shields.io/badge/CostOps-Infracost-A78BFA?style=for-the-badge)](#pipeline-stages)

Enterprise **Multi-Stage DevSecOps CI/CD Automation** suite for Terraform infrastructure on Azure using **Azure DevOps YAML templates** and **GitHub Actions**, secured with **Azure Workload Identity Federation (OIDC)**, automated **Checkov / Trivy / Gitleaks** scanning, **Infracost** estimation, environment approval gates (`Dev -> UAT -> Prod`), scheduled **Drift Detection**, and failure/deployment notifications.

---

## Pipeline Architecture

```mermaid
flowchart LR
    PR[Pull Request / Commit] --> VAL[Fmt, Init & Validate]
    VAL --> SEC[Checkov + Trivy + Gitleaks]
    SEC --> COST[Infracost Estimation]
    COST --> OIDC[Azure Workload Identity OIDC]
    OIDC --> DEV[Deploy Dev]
    DEV --> UAT[UAT Approval Gate & Deploy]
    UAT --> PROD[Prod Security Gate & Apply]
    PROD --> NOTIFY[Deployment Report & Alerts]
    CRON[Scheduled Drift Cron] --> DRIFT[Terraform Plan Exit Code]
    DRIFT --> NOTIFY
```

---

## Repository Structure

```text
azure-devsecops-cicd-automation/
├── azure-pipelines/
│   ├── azure-pipelines-iac.yml          # Multi-stage Dev -> UAT -> Prod YAML pipeline
│   ├── azure-pipelines-drift.yml        # Scheduled drift detection pipeline
│   └── templates/
│       ├── tf-validate-scan.yml         # Reusable fmt, validate, Checkov, Trivy & Gitleaks
│       ├── infracost-estimate.yml       # Reusable Infracost breakdown template
│       ├── tf-plan-apply.yml            # Reusable OIDC plan/apply template with approvals
│       └── notify-deployment.yml        # Failure & deployment reporting template
├── github-workflows/
│   ├── devsecops-iac-ci.yml             # GitHub Actions OIDC CI/CD pipeline (copy to .github/workflows/)
│   └── drift-detection.yml              # Scheduled drift check & alerting workflow (copy to .github/workflows/)
├── policies/
│   ├── .checkov.yaml                    # Checkov policy & severity rules
│   ├── .gitleaks.toml                   # Gitleaks secret scanning config
│   └── trivy.yaml                       # Trivy IaC misconfiguration config
├── scripts/
│   ├── detect-drift.sh                  # Terraform plan -detailed-exitcode wrapper
│   └── send-notification.py             # Teams/Slack webhook alert formatter
└── docs/
    └── workload-identity-federation.md  # Secret-less Azure OIDC federation guide
```

---

## Security & Compliance Gates

| Gate | Tool | Enforcement |
| :--- | :--- | :--- |
| **IaC Standards** | `terraform fmt` & `validate` | Fails fast on formatting drift or invalid syntax |
| **Secret Scanning** | `Gitleaks` | Blocks pipeline if credentials, tokens, or private keys exist |
| **IaC Security** | `Checkov` & `Trivy` | Evaluates CIS/Azure security benchmarks and fails on HIGH/CRITICAL findings |
| **Cost Visibility** | `Infracost` | Calculates monthly delta cost before `apply` |
| **Authentication** | Azure Workload Identity Federation | Short-lived OIDC tokens; zero stored `ARM_CLIENT_SECRET` |
| **Change Control** | Environment Approval Gates | Manual approval + security check before UAT & Production `apply` |

---

## Quick Start

### 1. Enable GitHub Actions Workflows (Optional)
```bash
mkdir -p .github/workflows
cp github-workflows/*.yml .github/workflows/
```

### 2. Configure Secrets / Variables (OIDC — Zero Client Secrets)
Set the following repository variables/secrets in Azure DevOps or GitHub Actions:
- `AZURE_CLIENT_ID`
- `AZURE_TENANT_ID`
- `AZURE_SUBSCRIPTION_ID`
- `INFRACOST_API_KEY`
- `ALERT_WEBHOOK_URL` (optional Teams/Slack webhook)

### 3. Test Drift Detection Locally
```bash
chmod +x scripts/detect-drift.sh
./scripts/detect-drift.sh ./terraform/environments/prod
```

### 4. Send a Sample Deployment Notification
```bash
python scripts/send-notification.py --status SUCCESS --environment prod --summary "Zero drift, 0 critical CVEs"
```
