output "name" {
  description = "Repository name."
  value       = github_repository.this.name
}

output "full_name" {
  description = "Repository name with the owner prefix."
  value       = github_repository.this.full_name
}

output "repo_id" {
  description = "Numeric GitHub repository ID."
  value       = github_repository.this.repo_id
}

output "node_id" {
  description = "GitHub GraphQL node ID."
  value       = github_repository.this.node_id
}

output "html_url" {
  description = "Repository URL on GitHub."
  value       = github_repository.this.html_url
}

output "ssh_clone_url" {
  description = "SSH URL for cloning the repository."
  value       = github_repository.this.ssh_clone_url
}
