# DNS cases (invented)

## Case 1
Office staff get 198.51.100.7 for www.kfl.example. 1.1.1.1 returns 203.0.113.10. The website moved to 203.0.113.10 last year. The office router's admin page has a "Static DNS" list.

## Case 2
External emails to anyone@kfl.example bounce with "no mail server for domain". `Resolve-DnsName kfl.example -Type MX` returns only an SOA record. A DNS change was made last Tuesday to add a new website record.

## Case 3
Since this morning nothing at kfl.example resolves anywhere, including from 1.1.1.1. The registrar sent three emails last month titled "Renewal reminder" to an address nobody reads.
