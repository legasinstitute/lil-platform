data "oci_identity_availability_domains" "ads" {
  compartment_id = var.tenancy_ocid
}

data "oci_core_images" "ubuntu" {
  compartment_id           = var.compartment_ocid
  operating_system         = "Canonical Ubuntu"
  operating_system_version = "24.04"
  shape                    = "VM.Standard.A1.Flex"
  sort_by                  = "TIMECREATED"
  sort_order               = "DESC"
}

data "oci_objectstorage_namespace" "ns" {
  compartment_id = var.compartment_ocid
}

resource "oci_core_vcn" "lil" {
  compartment_id = var.compartment_ocid
  cidr_blocks    = ["10.60.0.0/16"]
  display_name   = "lil-vcn"
  dns_label      = "lil"
}

resource "oci_core_internet_gateway" "lil" {
  compartment_id = var.compartment_ocid
  vcn_id         = oci_core_vcn.lil.id
  display_name   = "lil-igw"
}

resource "oci_core_route_table" "lil" {
  compartment_id = var.compartment_ocid
  vcn_id         = oci_core_vcn.lil.id
  display_name   = "lil-routes"
  route_rules {
    destination       = "0.0.0.0/0"
    network_entity_id = oci_core_internet_gateway.lil.id
  }
}

# No inbound web ports: the site is reached only through the Cloudflare Tunnel (outbound connection).
resource "oci_core_security_list" "lil" {
  compartment_id = var.compartment_ocid
  vcn_id         = oci_core_vcn.lil.id
  display_name   = "lil-security"

  egress_security_rules {
    destination = "0.0.0.0/0"
    protocol    = "all"
  }

  dynamic "ingress_security_rules" {
    for_each = toset(var.admin_ssh_cidrs)
    content {
      source   = ingress_security_rules.value
      protocol = "6"
      tcp_options {
        min = 22
        max = 22
      }
    }
  }

  ingress_security_rules {
    source   = "0.0.0.0/0"
    protocol = "1"
    icmp_options {
      type = 3
      code = 4
    }
  }
}

resource "oci_core_subnet" "lil" {
  compartment_id    = var.compartment_ocid
  vcn_id            = oci_core_vcn.lil.id
  cidr_block        = "10.60.1.0/24"
  display_name      = "lil-subnet"
  dns_label         = "app"
  route_table_id    = oci_core_route_table.lil.id
  security_list_ids = [oci_core_security_list.lil.id]
}

resource "oci_core_instance" "lil" {
  compartment_id      = var.compartment_ocid
  availability_domain = data.oci_identity_availability_domains.ads.availability_domains[0].name
  display_name        = "lil-app-1"
  shape               = "VM.Standard.A1.Flex"

  shape_config {
    ocpus         = var.ocpus
    memory_in_gbs = var.memory_gb
  }

  source_details {
    source_type             = "image"
    source_id               = data.oci_core_images.ubuntu.images[0].id
    boot_volume_size_in_gbs = var.boot_volume_gb
  }

  create_vnic_details {
    subnet_id        = oci_core_subnet.lil.id
    assign_public_ip = true
    hostname_label   = "lil-app-1"
  }

  metadata = {
    ssh_authorized_keys = var.ssh_public_key
    user_data           = base64encode(file("${path.module}/cloud-init.yaml"))
  }

  lifecycle {
    ignore_changes = [source_details[0].source_id, metadata["user_data"]]
  }
}

# Nightly encrypted backups land here (Always Free includes 20 GB of Object Storage).
resource "oci_objectstorage_bucket" "backups" {
  compartment_id = var.compartment_ocid
  namespace      = data.oci_objectstorage_namespace.ns.namespace
  name           = "lil-backups"
  access_type    = "NoPublicAccess"
  versioning     = "Enabled"
}
