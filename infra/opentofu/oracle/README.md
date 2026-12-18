# Oracle Cloud (Always Free) for LIL

Creates one Ampere A1 server (2 OCPU, 12 GB, 100 GB disk), a private network with no inbound web ports
(the site is reached through a Cloudflare Tunnel), optional SSH from listed addresses only, and a private
versioned bucket for backups. Limits are enforced by variable validation so the tenancy stays inside Always Free.

Inputs (GitHub Actions secrets, passed as `TF_VAR_*`): `OCI_TENANCY_OCID`, `OCI_USER_OCID`, `OCI_FINGERPRINT`,
`OCI_PRIVATE_KEY`, `OCI_REGION`, `OCI_COMPARTMENT_OCID`, and the operations SSH public key.

Nothing is created until the owner approves the plan. State storage is decided at go-live (encrypted OpenTofu state
in the backup bucket is the default proposal).
