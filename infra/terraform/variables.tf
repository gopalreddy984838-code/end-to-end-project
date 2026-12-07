variable "aws_region" {
  type = string
  default = "ap-south-1"
}

variable "project_name" {
  type = string
  default = "waypoint-travel"
}

variable "cluster_name" {
  type = string
  default = "waypoint-travel-eks"
}

variable "kubernetes_version" {
  type = string
  default = "1.33"
}

variable "vpc_cidr" {
  type = string
  default = "10.0.0.0/16"
}

variable "node_instance_types" {
  type = list(string)
  default = ["m7i-flex.large"]
}

variable "node_desired_size" {
  type = number
  default = 2
}

variable "node_min_size" {
  type = number
  default = 1
}

variable "node_max_size" {
  type = number
  default = 3
}

variable "github_org" {
  type = string
  description = "gopalreddy984838-code"
}

variable "github_repo" {
  type = string
  description = "end-to-end-project"
}

