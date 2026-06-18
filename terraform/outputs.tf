output "namespace" {
  value = kubernetes_namespace.aisecops.metadata[0].name
}
