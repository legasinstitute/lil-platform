output "public_ip" {
  value = oci_core_instance.lil.public_ip
}
output "backup_bucket" {
  value = oci_objectstorage_bucket.backups.name
}
