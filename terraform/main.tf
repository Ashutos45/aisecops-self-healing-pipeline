terraform {
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.23.0"
    }
  }
}

provider "kubernetes" {
  config_path = var.kube_config
}

resource "kubernetes_namespace" "aisecops" {
  metadata {
    name = var.namespace
  }
}

resource "kubernetes_config_map" "app_config" {
  metadata {
    name      = "app-config"
    namespace = kubernetes_namespace.aisecops.metadata[0].name
  }

  data = {
    USE_MOCK_MODEL = "true"
    REDIS_HOST     = "redis-service"
    REDIS_PORT     = "6379"
    REMEDIATION_ISOLATE_THRESHOLD   = "10"
    REMEDIATION_ROLLBACK_THRESHOLD  = "25"
    REMEDIATION_EMERGENCY_THRESHOLD = "50"
  }
}
