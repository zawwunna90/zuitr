variable "repo_url" { type = string }
variable "my_ip" { type = string } # e.g. "1.2.3.4/32"
variable "public_key_path" { type = string } # e.g. "~/.ssh/id_ed25519.pub"

variable "db_password" {
  type      = string
  sensitive = true
  validation {
    condition     = can(regex("^[A-Za-z0-9]{12,}$", var.db_password))
    error_message = "Use at least 12 letters and digits."
  }
}

variable "repo_branch" {
  type        = string
  description = ""
}

variable "github_token" {
  type        = string
  sensitive   = true
  default     = ""
  description = ""
}

variable "repo_url" {
  type = string
  validation {
    condition     = startswith(var.repo_url, "https://")
    error_message = "Use the HTTPS address"
  }
}