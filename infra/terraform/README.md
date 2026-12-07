# Terraform infrastructure

Run from this directory. Terraform creates a VPC, public/private subnets, one NAT gateway, an EKS cluster with a managed node group, two ECR repositories, and a GitHub Actions OIDC role.

## Prerequisites
- AWS CLI authenticated as an IAM principal allowed to create VPC, EC2, EKS, ECR, IAM and related resources.
- Terraform >= 1.6
- GitHub repository with default deployment branch `main`.

## Deploy
```bash
cp terraform.tfvars.example terraform.tfvars
# Edit github_org and github_repo
terraform init
terraform fmt -recursive
terraform validate
terraform plan
terraform apply
```

Save the output `github_actions_role_arn` in GitHub repository Settings > Secrets and variables > Actions as `AWS_GITHUB_ACTIONS_ROLE_ARN`.

Configure GitHub Actions secrets:
- `GROQ_API_KEY` (required by the default Groq model)
- `OPENAI_API_KEY` (only if using OpenAI)
- `TAVILY_API_KEY`
- `AVIATION_STACK_API_KEY`
- `OPENWEATHER_API_KEY`
- `LOGFIRE_TOKEN`
- `LANGFUSE_PUBLIC_KEY`
- `LANGFUSE_SECRET_KEY`

Optional repository variable:
- `LANGFUSE_HOST` (default in workflow is cloud.langfuse.com)

Push to `main` to test, build, push and deploy.

## Connect to cluster
```bash
aws eks update-kubeconfig --region ap-south-1 --name waypoint-travel-eks
kubectl get nodes
kubectl get pods -n waypoint
kubectl get svc -n waypoint
```

The frontend Service is `LoadBalancer`. Wait for its `EXTERNAL-IP` / hostname:
```bash
kubectl get svc travel-frontend -n waypoint -w
```
Open `http://<hostname>`.

## Cost and cleanup
EKS control plane, EC2 nodes, NAT Gateway, load balancer, EBS and data transfer incur charges. This is not a ₹500/month setup. For a lower-cost development environment, use one small node, schedule the cluster down where appropriate, and destroy it when unused. `terraform destroy` deletes infrastructure and workloads; back up any data first.
