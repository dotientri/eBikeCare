output "kubeconfig" {
  description = "K3s kubeconfig path on the local machine"
  value       = "/etc/rancher/k3s/k3s.yaml"
}

output "kubectl_command" {
  description = "kubectl command for the local K3s cluster"
  value       = "sudo k3s kubectl"
}