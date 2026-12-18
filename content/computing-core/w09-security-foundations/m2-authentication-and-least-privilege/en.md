---
id: m2-authentication-and-least-privilege
lang: en
title: "Authentication and least privilege"
minutes: 150
outcomes:
  - "Explain authentication, authorisation and accounting (AAA)."
  - "Review accounts and privileges on Linux and Windows and remove what is not needed."
  - "Design role-based access for a small organisation."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** Who are all these admins?

The office file server has 14 administrator accounts. KFL has 3 IT people. There is an account called `temp` from 2024 and one for a contractor who left last year. Review who can do what, remove what nobody needs, and propose roles so it does not happen again.

## Concept

**AAA**

- **Authentication**: proving who you are (password, MFA, passkey; Online Safety Week 1).
- **Authorisation**: what you are allowed to do once in (permissions, roles; Week 2).
- **Accounting / auditing**: recording what you did (logs) so actions can be traced.

**Least privilege**: every account gets only what its job needs, for only as long as needed. **Separation of duties**: no single person can both create and approve a payment. **Role-based access control (RBAC)**: permissions are given to roles (Finance, Dispatcher, IT Admin), people are given roles.

**Account hygiene**

- One named account per person; no shared logins.
- Separate admin accounts from daily accounts (`kwame` and `kwame-admin`).
- Disable leavers on their last day (joiner-mover-leaver process).
- Service accounts for programs, with only the rights they need and no interactive login.
- Review all accounts and privileges regularly (quarterly is common).

**Reviewing on Linux**

```bash
getent passwd | awk -F: '$3 >= 1000 {print $1}'   # human accounts
getent group sudo                                  # who has admin rights
sudo lastlog | head -30                            # last logins
sudo chage -l username                             # password ageing
sudo usermod -L temp                               # lock an account
```

**Reviewing on Windows**

```powershell
Get-LocalUser | Select-Object Name, Enabled, LastLogon
Get-LocalGroupMember Administrators
Disable-LocalUser -Name temp
```

**Visual:** the interactive "Roles matrix" lets you assign permissions to roles and people to roles, then highlights anyone who can both create and approve payments.

## Watch it done

Kwame lists the administrators, matches each to a person and a reason, and finds: 3 IT staff, 6 people given admin "to install printers", `temp`, the ex-contractor, 2 service accounts with interactive login. He disables the leaver and `temp`, removes the 6 from administrators (adding a printer-install permission through a role instead), sets the service accounts to non-interactive, and writes the change record.

## Lab

1. In your Linux lab, run `sudo bash CC/W09/messy-accounts.sh` (Lab Kit; read it first: it only creates practice users and groups). It creates 12 practice accounts with problems.
2. Review them with the commands above. Record each account, its groups, last login and your decision (keep, remove admin, lock, delete) in `CC/W09/account-review.csv` with a reason.
3. Apply your decisions.
4. Design an RBAC matrix for KFL in `CC/W09/roles.md`: at least five roles, their permissions, and one separation-of-duties rule.
5. Run `lil-check cc-w09-m2`. It checks the practice accounts' final state.

## Your variation

A manager insists on keeping admin rights "in case I need to install something". Write a polite reply offering a safer alternative.

## Check

Answer the questions in this Mission's check.

## Workplace note

Access reviews and leaver processes are among the most frequent audit findings. Excess privilege turns a single phished account into a company-wide incident; least privilege limits the damage.
