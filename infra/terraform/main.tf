resource "terraform_data" "k3s_server" {
  count = var.bootstrap_k3s ? 1 : 0

  triggers_replace = [var.k3s_version, var.k3s_cluster_init]

  provisioner "local-exec" {
    interpreter = ["/bin/sh", "-c"]
    command     = <<-EOT
      set -eu
      if command -v k3s >/dev/null 2>&1; then
        echo "K3s is already installed"
        exit 0
      fi
      curl --fail --silent --show-error --location https://get.k3s.io \
        | INSTALL_K3S_VERSION='${var.k3s_version}' sh -s - server \
          --write-kubeconfig-mode 644
    EOT
  }
}