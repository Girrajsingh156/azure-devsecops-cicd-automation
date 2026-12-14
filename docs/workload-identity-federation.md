# Azure Workload Identity Federation (OIDC) Setup

## Overview
All pipelines authenticate to Microsoft Entra ID and Azure Resource Manager using **Workload Identity Federation (OIDC)**—eliminating long-lived client secrets (`ARM_CLIENT_SECRET`).

## Setup Steps
1. Create a User-Assigned Managed Identity or Entra App Registration per environment (`dev`, `uat`, `prod`).
2. Assign least-privilege RBAC roles on target Subscription / Resource Group and Remote State Storage Account (`Storage Blob Data Contributor`).
3. Add Federated Identity Credentials:
   - **GitHub Actions:** `repo:Girrajsingh156/<repo>:environment:<env>`
   - **Azure DevOps:** Service Connection using Workload Identity Federation (`sc-azure-oidc-<env>`)
4. Configure Terraform backend with `use_oidc = true`.
