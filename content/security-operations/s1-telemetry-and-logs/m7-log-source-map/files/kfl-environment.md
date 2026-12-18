# KFL environment (for the log source guide). Invented.

Offices: Freetown (HQ), Accra, Lagos, Nairobi (SOC). AWS account for photos, data warehouse and the customer portal's backend.

Identity: on-premises Active Directory (domain kfl.local, DCs in Lagos and Freetown) synced to Microsoft Entra ID; Microsoft 365 for email and files.

Endpoints: about 180 Windows 11 laptops (Microsoft Defender; Sysmon on finance laptops only), 25 Android tablets for drivers.

Servers: Windows file servers (Lagos, Freetown), Ubuntu customer portal (nginx + PHP) in Nairobi behind a load balancer, courier integration server (Ubuntu), backup server.

Network: FortiGate-class firewalls per office (traffic and VPN logs), Zeek sensor at Nairobi only (S2), office DNS via firewall resolvers, Cloudflare in front of the public website.

Logging today: Windows Security from DCs and servers forwarded to the log store (90 days); Linux auth/syslog from portal and courier servers (30 days); nginx logs (14 days); CloudTrail management events (1 year, S3); Entra sign-ins (30 days, licence limit); M365 unified audit (90 days); firewall logs (30 days); VPN logs (30 days); Zeek (Nairobi, 14 days).
