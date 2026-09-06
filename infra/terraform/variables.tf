variable "bootstrap_k3s" {
  description = "Install K3s on the machine running terraform apply"
  type        = bool
  default     = false
}

variable "k3s_version" {
  description = "K3s release to install"
  type        = string
  default     = "v1.31.5+k3s1"
}

variable "k3s_cluster_init" {
  description = "Initialize a K3s server cluster"
  type        = bool
  default     = true
}