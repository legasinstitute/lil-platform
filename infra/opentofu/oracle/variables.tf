# Credentials come from GitHub Actions secrets as TF_VAR_* environment variables. Never put values here.
variable "tenancy_ocid" {
  type      = string
  sensitive = true
}
variable "user_ocid" {
  type      = string
  sensitive = true
}
variable "fingerprint" {
  type      = string
  sensitive = true
}
variable "private_key" {
  type      = string
  sensitive = true
}
variable "region" {
  type = string
}
variable "compartment_ocid" {
  type      = string
  sensitive = true
}

variable "ssh_public_key" {
  description = "Public key of the LIL operations account (the private key stays in Bitwarden)."
  type        = string
}

variable "admin_ssh_cidrs" {
  description = "Addresses allowed to reach SSH. Empty means no SSH from the internet."
  type        = list(string)
  default     = []
}

# Always Free limits (from 15 June 2026): 2 OCPU and 12 GB in total for Ampere A1, 200 GB block storage.
variable "ocpus" {
  type    = number
  default = 2
  validation {
    condition     = var.ocpus >= 1 && var.ocpus <= 2
    error_message = "Always Free allows at most 2 OCPUs for Ampere A1. Going over disables the instance."
  }
}
variable "memory_gb" {
  type    = number
  default = 12
  validation {
    condition     = var.memory_gb >= 6 && var.memory_gb <= 12
    error_message = "Always Free allows at most 12 GB for Ampere A1."
  }
}
variable "boot_volume_gb" {
  type    = number
  default = 100
  validation {
    condition     = var.boot_volume_gb >= 50 && var.boot_volume_gb <= 150
    error_message = "Keep the boot volume within the 200 GB Always Free block storage, with room for backups."
  }
}
