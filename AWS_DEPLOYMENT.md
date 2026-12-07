# Waypoint AI — AWS EKS deployment

See `infra/terraform/README.md` for the full sequence.

## High-level sequence
1. Create AWS infrastructure with Terraform from `infra/terraform`.
2. Add GitHub repository secrets, including the Terraform output `github_actions_role_arn`.
3. Push to the `main` branch.
4. GitHub Actions runs backend tests and frontend build, pushes immutable SHA-tagged images to ECR, updates the Kubernetes Secret, and deploys to EKS.
5. Get the public frontend hostname using `kubectl get svc travel-frontend -n waypoint`.

## Application-specific notes
- The frontend image is built with `VITE_API_BASE_URL=/api/v1`; Nginx proxies `/api/` to the backend Kubernetes Service.
- Backend API keys are supplied at runtime using Kubernetes Secret `travel-backend-secrets`.
- `ENABLE_EXTERNAL_MCP` remains false unless explicitly set. Configure MCP executables and credentials before enabling external integrations.
- Your current project uses an in-memory LangGraph checkpointer by default. Multiple replicas do not provide durable shared conversation state. Configure and test a persistent PostgreSQL checkpointer before relying on multi-replica stateful workflows.
- `CORS_ORIGINS` is set to `*` for this initial single-origin Nginx proxy deployment. Tighten this if you later expose the API separately.
- The included health routes are lightweight process checks, not dependency readiness checks.

## Security before production
Restrict EKS public API endpoint CIDRs to your administration IP range; add TLS and a domain; use AWS Secrets Manager/External Secrets for production secret rotation; set authentication, rate limiting, network policies, resource autoscaling and durable database backups. Review GitHub Actions action versions and pin third-party actions to commit SHAs for hardened supply-chain security.
