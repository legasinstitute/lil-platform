---
id: m2-users-permissions-files
lang: en
title: "Users, groups and permissions"
minutes: 150
outcomes:
  - "Create users and groups on Linux and Windows."
  - "Read and set Linux permissions (rwx, octal) and ownership."
  - "Apply least privilege to a shared folder."
kit: "lil-computing-core@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2026-12-18}
---

## Ticket

**From:** Kwame Mensah
**Subject:** Everyone can read the payroll folder

On the file server, the `payroll` folder is readable by every account, including the drivers' shared login. Fix it: only the finance group may read and write, the auditor may read, nobody else may enter. Then explain to me exactly why your settings work.

## Concept

Every file and process belongs to a **user**. Users are collected into **groups** so permissions can be given once to many people.

**Linux permissions** come in three sets: **owner**, **group**, **others**. Each set has three bits:

| Bit | On a file | On a folder |
|---|---|---|
| `r` read (4) | read contents | list names inside |
| `w` write (2) | change contents | create, delete, rename inside |
| `x` execute (1) | run as a program | enter (`cd`) and reach files inside |

`ls -l` shows them: `-rw-r-----  1 mariama finance  report.csv` means owner `rw-`, group `r--`, others `---`. In **octal** that is `640` (6 = 4+2, 4, 0).

Commands: `chmod 640 file`, `chmod -R` for folders, `chown user:group file`, `sudo groupadd finance`, `sudo useradd -m -G finance hawa`, `sudo usermod -aG finance hawa`, `id hawa`, `groups`.

**The setgid bit** on a shared folder (`chmod g+s` or `2770`) makes new files inherit the folder's group, so team files stay team files.

**Windows** uses access control lists (ACLs): each file or folder lists users or groups with permissions (Read, Write, Modify, Full control), usually inherited from the parent. View and set them in **Properties > Security**, or with `icacls`:

```powershell
icacls D:\payroll
icacls D:\payroll /inheritance:r /grant "finance:(OI)(CI)M" /grant "auditors:(OI)(CI)RX"
```

**Least privilege:** give each person the minimum access needed for their job, through groups, never by sharing logins. Remove access when roles change.

**Visual:** the linked view "Permission bits" lets you tick r, w and x for owner, group and others and shows the octal number, the `ls -l` string, and what Hawa, the auditor and a driver can do.

## Watch it done

In his Linux lab Kwame recreates the problem and fixes it:

```bash
sudo groupadd finance; sudo groupadd auditors
sudo useradd -m -G finance hawa; sudo useradd -m -G auditors audit1; sudo useradd -m driver1
sudo mkdir -p /srv/payroll && sudo chown root:finance /srv/payroll
sudo chmod 2770 /srv/payroll            # rwx for owner and finance, nothing for others
sudo setfacl -m g:auditors:rx /srv/payroll   # auditors may enter and read
sudo -u driver1 ls /srv/payroll         # Permission denied
```

He explains: others have no `x`, so `driver1` cannot even enter; the ACL gives auditors read and enter only.

## Lab

1. In your Linux lab, run `lil-check seed cc-w02` inside Linux. It prints the commands to create a practice `/srv/kfl` tree (you run them with `sudo`, reading each one first).
2. Create groups `finance`, `operations`, `auditors` and users `hawa` (finance), `abu` (operations), `audit1` (auditors), `driver1` (no group).
3. Set `/srv/kfl/payroll` so finance reads and writes, auditors read only, others nothing; `/srv/kfl/schedules` so operations writes and everyone reads.
4. Prove it: for each user, try to list, read and create a file in both folders (`sudo -u USER ...`). Record results in `CC/W02/permissions-test.md`.
5. Run `lil-check cc-w02-m2` (it reads the real permissions with `stat` and compares them with the brief).

## Your variation

Someone suggests `chmod -R 777 /srv/kfl` "to stop permission errors". Explain in three sentences what it does and why it is dangerous.

## Check

Answer the questions in this Mission's check.

## Workplace note

Access reviews (who has access to what, and should they still?) are a standard control in audits such as ISO 27001 and SOC 2. Most data breaches inside organisations involve someone having more access than they needed. Groups, least privilege and documented changes are how you prevent it.
