output "aws_region" {
  value = var.aws_region
}
output "cluster_name" {
  value = module.eks.cluster_name
}
output "cluster_endpoint" {
  value = module.eks.cluster_endpoint
}
output "backend_ecr_url" {
  value = aws_ecr_repository.app["waypoint-travel-backend"].repository_url
}
output "frontend_ecr_url" {
  value = aws_ecr_repository.app["waypoint-travel-frontend"].repository_url
}
output "github_actions_role_arn" {
  value = aws_iam_role.github_actions.arn
}
output "vpc_id" {
  value = module.vpc.vpc_id
}
