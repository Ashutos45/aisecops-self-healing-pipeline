variable "namespace" {
  description = "The Kubernetes namespace to deploy into"
  type        = string
  default     = "aisecops"
}

variable "kube_config" {
  description = "Path to the kubeconfig file"
  type        = string
  default     = "~/.kube/config"
}
