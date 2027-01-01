---
id: m2-database-logs
lang: en
title: "Databases and logs"
minutes: 540
outcomes:
  - "Explain with an experiment why a file is not enough as soon as two people write."
  - "Run PostgreSQL, move about in it, and give each program exactly the rights that it needs."
  - "Find out why a database is slow, stuck, or refuses new connections."
  - "Set up a database with roles, passwords and changes from scripts that may run twice."
  - "Limit every log on a machine, and prove how much space all logs can take at most."
kit: "lil-linux-administration@0.1.0"
signoff: {expert: "Alfred Semion Bockarie", date: 2027-01-01}
book: complete
own_folders: true
---
## Ticket

**From:** Sorie Kanu
**Subject:** Minus one bag of rice

On Saturday two of our shops sold the last bag of rice. Both of them. At the same second. The stock file now says `-1`, and a customer in Makeni says something else.

The developers have moved the stock into a real database. It is called PostgreSQL, and it will run on our server. They say: "You only have to install it."

"Only" is a word that makes me nervous. I want you to know who may do what in there, what you do when it is slow, and what you do when nothing moves any more.

And there is a second thing that belongs to it. Everything that we run writes logs. In June a log filled the disk. I would like you to be able to tell me a **number**: how large can all the logs on this server become together, at the very most?

## Before you begin

You need services (chapter 2), scripts (chapter 7) and lesson 1 of this chapter. You need no knowledge of databases. Work in seven sittings of about 75 minutes.

```console
$ mkdir -p ~/lil/linux/w08/db && cd ~/lil/linux/w08/db
$ sudo apt-get update > /dev/null; sudo apt-get install -y postgresql logrotate > /dev/null 2>&1; psql --version; pg_lsclusters
psql (PostgreSQL) 16.16 (Ubuntu 16.16-0ubuntu0.24.04.1)
Ver Cluster Port Status Owner    Data directory              Log file
16  main    5432 online postgres /var/lib/postgresql/16/main /var/log/postgresql/postgresql-16-main.log
```

If the last line says `online`, your database is running. Ubuntu has already made it.

## Concept

### 1. The storekeeper

A file is a shelf in an open yard. Everybody can go there, take something, and put something back. As long as there is one person, that is fine.

A database is a store with a **storekeeper**. Nobody but him touches the shelves. You stand at the counter and say what you want: "Take off one bag of rice, but only if there is one." He does one thing after the other, he writes everything into his book **before** he does it, and he knows who you are and what you may ask for.

| In the store | In PostgreSQL |
|---|---|
| the storekeeper | the server process |
| the counter | the connection (port 5432, or a socket file) |
| the language at the counter | SQL |
| his book, written first | the WAL: after a power cut he reads it and knows what was going on |
| "both or neither" | a transaction |
| the list of who may do what | roles and rights |
| the register at the back: "rice is on shelf 7" | an index |

### 2. Four promises

| Promise | Means | Without it |
|---|---|---|
| **A**tomic | all of it or nothing | money is taken off, but not added |
| **C**onsistent | the rules are always true | stock of `-1` |
| **I**solated | two people do not disturb each other | the ticket |
| **D**urable | what is confirmed stays, also after a power cut | the receipt is there, the sale is not |

### 3. Logs, twice

| | Journal | Files in `/var/log` |
|---|---|---|
| who writes | everything that systemd starts | programs with a log of their own: nginx, PostgreSQL |
| who limits it | `journald.conf`: a number | `logrotate`: rules for each file |
| if nobody limits it | at most 10 percent of the disk, 4 GB | **without end** |

## Watch it done

"I will show you the ticket," says Sorie. "Two shops, each sells 300 bags. First with a file:"

```console
$ echo 1000 > stock.txt; sell() { for i in $(seq 300); do n=$(cat stock.txt); echo $((n - 1)) > stock.txt; done; }
$ sell & sell & wait; echo "there should be 400, and there are $(cat stock.txt)"
[1] 3015
[2] 3017
there should be 400, and there are -22
```

"Start it again, and you will get another wrong number. Two things go wrong. Both read the same number, both take one off, both write: one of the two sales has disappeared, hundreds of times. And worse: `>` empties the file **before** it writes. Whoever reads in this instant finds nothing, and begins at zero. Now the same with the storekeeper:"

```console
$ pg() { (cd / && sudo -u postgres psql -X -q -P pager=off "$@"); }
$ pg -c "CREATE TABLE stock (what text PRIMARY KEY, bags int CHECK (bags >= 0)); INSERT INTO stock VALUES ('rice', 1000);"
$ sell() { for i in $(seq 300); do echo "UPDATE stock SET bags = bags - 1 WHERE what = 'rice';"; done | pg; }
$ sell & sell & wait; pg -c "TABLE stock;"
[1] 3623
[2] 3624
 what | bags
------+------
 rice |  400
(1 row)

```

"400. And look at the rule in the first line, `CHECK (bags >= 0)`. I try to sell more than there is:"

```console
$ pg -c "UPDATE stock SET bags = bags - 500 WHERE what = 'rice';"   # fails
ERROR:  new row for relation "stock" violates check constraint "stock_bags_check"
DETAIL:  Failing row contains (rice, -100).
$ pg -c "TABLE stock;" -c "DROP TABLE stock;"
 what | bags
------+------
 rice |  400
(1 row)

```

"**There will never be a -1 again.** Not because the programs are careful, but because the storekeeper does not do it. That is why we have a database."

## Lab

### Part A. Moving about (sitting 1)

**A1. Who are you?** You have just used a small helper, `pg`. This is why:

```console
$ psql -c "SELECT 1"   # fails
psql: error: connection to server on socket "/var/run/postgresql/.s.PGSQL.5432" failed: FATAL:  role "ama" does not exist
$ sudo grep -vE '^#|^$' /etc/postgresql/16/main/pg_hba.conf
local   all             postgres                                peer
local   all             all                                     peer
host    all             all             127.0.0.1/32            scram-sha-256
host    all             all             ::1/128                 scram-sha-256
local   replication     all                                     peer
host    replication     all             127.0.0.1/32            scram-sha-256
host    replication     all             ::1/128                 scram-sha-256
```

`role "ama" does not exist`. The database has users of its own, called **roles**. After the installation there is only one: `postgres`, the all-powerful. And the file `pg_hba.conf` says how somebody proves who he is:

| Column | Example | Means |
|---|---|---|
| how he comes | `local` / `host` | socket file on this machine / network |
| to which database | `all` | |
| as which role | `postgres` | |
| from where | `127.0.0.1/32` | |
| proof | `peer` | "the operating system says that you are Linux user X, then you are role X" |
| | `scram-sha-256` | a password, never sent openly |

So the Linux user `postgres` may in without a password. Hence `sudo -u postgres`. (The `cd /` in the helper only prevents a complaint: `postgres` may not look into your home folder. And `-P pager=off` stops `psql` from showing long answers page by page and waiting for a key.)

**A2. The commands with a backslash.** Start `sudo -u postgres psql` and try them. Here they are as single commands:

```console
$ pg -c '\l' | cut -c1-24 | grep -v '^  *|'; pg -c '\du'

   Name    |  Owner   |
-----------+----------+-
 postgres  | postgres |
 template0 | postgres |
 template1 | postgres |
(3 rows)

                             List of roles
 Role name |                         Attributes
-----------+------------------------------------------------------------
 postgres  | Superuser, Create role, Create DB, Replication, Bypass RLS

```

| Command | Shows |
|---|---|
| `\l` | databases |
| `\c NAME` | go into a database |
| `\dt` | tables |
| `\d NAME` | one table, exactly |
| `\du` | roles |
| `\x` | one column below the other, for wide tables |
| `\?`, `\h UPDATE` | help |
| `\q` | leave |

If the prompt suddenly looks like `postgres-#` instead of `postgres=#`, it is waiting for your **semicolon**.

**A3. A database for the shops.** Save the SQL in files, as with scripts:

Save this as `001-tables.sql`:

```sql
-- file: 001-tables.sql      The stock of the KFL shops
CREATE TABLE shop (
  id    int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name  text NOT NULL UNIQUE
);
CREATE TABLE article (
  id    int GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  name  text NOT NULL UNIQUE,
  price numeric(10,2) NOT NULL CHECK (price > 0)
);
CREATE TABLE stock (
  shop_id    int NOT NULL REFERENCES shop,
  article_id int NOT NULL REFERENCES article,
  bags       int NOT NULL CHECK (bags >= 0),
  PRIMARY KEY (shop_id, article_id)
);
CREATE TABLE sale (
  id         bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  at         timestamptz NOT NULL DEFAULT now(),
  shop_id    int NOT NULL REFERENCES shop,
  article_id int NOT NULL REFERENCES article,
  bags       int NOT NULL CHECK (bags > 0),
  price      numeric(10,2) NOT NULL
);
```

Save this as `002-start.sql`:

```sql
-- file: 002-start.sql
INSERT INTO shop (name) VALUES ('Freetown'), ('Bo'), ('Makeni');
INSERT INTO article (name, price) VALUES ('rice', 450), ('beans', 300), ('oil', 380);
INSERT INTO stock SELECT s.id, a.id, 100 FROM shop s CROSS JOIN article a;
```

```console
$ pg -c 'CREATE DATABASE trial;'; pg -v ON_ERROR_STOP=1 -1 -d trial < 001-tables.sql && pg -v ON_ERROR_STOP=1 -1 -d trial < 002-start.sql && pg -d trial -c '\dt' -c '\d stock'
          List of relations
 Schema |  Name   | Type  |  Owner
--------+---------+-------+----------
 public | article | table | postgres
 public | sale    | table | postgres
 public | shop    | table | postgres
 public | stock   | table | postgres
(4 rows)

                 Table "public.stock"
   Column   |  Type   | Collation | Nullable | Default
------------+---------+-----------+----------+---------
 shop_id    | integer |           | not null |
 article_id | integer |           | not null |
 bags       | integer |           | not null |
Indexes:
    "stock_pkey" PRIMARY KEY, btree (shop_id, article_id)
Check constraints:
    "stock_bags_check" CHECK (bags >= 0)
Foreign-key constraints:
    "stock_article_id_fkey" FOREIGN KEY (article_id) REFERENCES article(id)
    "stock_shop_id_fkey" FOREIGN KEY (shop_id) REFERENCES shop(id)

```

`-v ON_ERROR_STOP=1 -1` is the `set -e` of `psql`: stop at the first mistake, and undo everything of this file. **Never run a file without it.**

**A4. Ask questions.**

```console
$ pg -d trial -c "SELECT name, price FROM article WHERE price > 350 ORDER BY price DESC;"
 name | price
------+--------
 rice | 450.00
 oil  | 380.00
(2 rows)

$ pg -d trial -c "SELECT s.name AS shop, a.name AS article, k.bags FROM stock k JOIN shop s ON s.id = k.shop_id JOIN article a ON a.id = k.article_id WHERE a.name = 'rice' ORDER BY 1;"
   shop   | article | bags
----------+---------+------
 Bo       | rice    |  100
 Freetown | rice    |  100
 Makeni   | rice    |  100
(3 rows)

$ pg -d trial -c "INSERT INTO stock VALUES (99, 1, 5);"   # fails
ERROR:  insert or update on table "stock" violates foreign key constraint "stock_shop_id_fkey"
DETAIL:  Key (shop_id)=(99) is not present in table "shop".
$ pg -d trial -c "DELETE FROM shop WHERE name = 'Bo';"   # fails
ERROR:  update or delete on table "shop" violates foreign key constraint "stock_shop_id_fkey" on table "stock"
DETAIL:  Key (id)=(2) is still referenced from table "stock".
```

The last two: a stock for a shop that does not exist, and a shop that disappears although it still has stock. `REFERENCES` prevents both.

For scripts you want no frame: `-A` (no filling), `-t` (only the rows), `-F ';'` (separator).

```console
$ pg -d trial -At -F ';' -c "SELECT name, price FROM article ORDER BY id;" | while IFS=';' read -r n p; do echo "$n costs $p"; done
rice costs 450.00
beans costs 300.00
oil costs 380.00
```

**Try it yourself, round 1.** 1. How much are all the bags in Bo worth together? 2. Add an article `sugar` for 290 and give each shop 40 bags, in **one** transaction. 3. What does `UPDATE article SET price = 1;` do, and how do you get out of it?

**Answers.**

```console
$ pg -d trial -c "SELECT sum(k.bags * a.price) AS worth FROM stock k JOIN article a ON a.id = k.article_id JOIN shop s ON s.id = k.shop_id WHERE s.name = 'Bo';"
   worth
-----------
 113000.00
(1 row)

$ pg -d trial -1 -c "INSERT INTO article (name, price) VALUES ('sugar', 290); INSERT INTO stock SELECT s.id, a.id, 40 FROM shop s, article a WHERE a.name = 'sugar';"
$ printf '%s\n' 'BEGIN;' 'UPDATE article SET price = 1;' 'SELECT name, price FROM article;' 'ROLLBACK;' 'SELECT name, price FROM article;' | pg -d trial
 name  | price
-------+-------
 rice  |  1.00
 beans |  1.00
 oil   |  1.00
 sugar |  1.00
(4 rows)

 name  | price
-------+--------
 rice  | 450.00
 beans | 300.00
 oil   | 380.00
 sugar | 290.00
(4 rows)

```

3 changes **all** prices, because the `WHERE` is missing. Hence the habit: with every change by hand write `BEGIN;` first, look at the result, and only then `COMMIT;` or `ROLLBACK;`.

*A good place to stop.*

### Part B. Who may what? (sitting 2)

**B1. The usual mistake.** In many companies the program signs in as `postgres`, "because then it works". Then one mistake in the web page is enough, and a stranger may do everything: read all databases, delete everything, and even **start programs on the server**:

```console
$ pg -At -c "COPY (SELECT 1) TO PROGRAM 'id > /tmp/who-am-i';" -c "SELECT pg_read_file('/tmp/who-am-i');"
uid=104(postgres) gid=106(postgres) groups=106(postgres),105(ssl-cert)

```

That was a command in the database, and it ran on the machine. So: three roles for each database.

| Role | May | Signs in? |
|---|---|---|
| `shop_owner` | build and change tables | no. Only used for changes |
| `shop_app` | read and write rows | yes, the program |
| `shop_read` | only read | yes, reports and people |

**B2. Build it by hand.** (Later a script does it.)

```console
$ cat > roles.sql <<'END'
> CREATE ROLE shop_owner NOLOGIN;
> CREATE ROLE shop_app  LOGIN PASSWORD 'practice-app';
> CREATE ROLE shop_read LOGIN PASSWORD 'practice-read';
> CREATE DATABASE shop OWNER shop_owner;
> REVOKE ALL ON DATABASE shop FROM PUBLIC;
> GRANT CONNECT ON DATABASE shop TO shop_app, shop_read;
> \c shop
> ALTER SCHEMA public OWNER TO shop_owner;
> GRANT USAGE ON SCHEMA public TO shop_app, shop_read;
> ALTER DEFAULT PRIVILEGES FOR ROLE shop_owner GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO shop_app;
> ALTER DEFAULT PRIVILEGES FOR ROLE shop_owner GRANT USAGE, SELECT ON SEQUENCES TO shop_app;
> ALTER DEFAULT PRIVILEGES FOR ROLE shop_owner GRANT SELECT ON TABLES TO shop_read;
> END
$ pg -v ON_ERROR_STOP=1 < roles.sql; (echo 'SET ROLE shop_owner;'; cat 001-tables.sql 002-start.sql) | pg -v ON_ERROR_STOP=1 -1 -d shop && echo built
built
```

`ALTER DEFAULT PRIVILEGES` is the line that is forgotten most often. It says: "**Also for tables that do not exist yet.**" Without it everything works until the first new table, and then the program says `permission denied`.

**B3. Prove it.** A right that you have not tested is a hope:

```console
$ app() { PGPASSWORD=practice-app psql -X -q -h 127.0.0.1 -U shop_app -d "${DB:-shop}" "$@"; }; reader() { PGPASSWORD=practice-read psql -X -q -h 127.0.0.1 -U shop_read -d shop "$@"; }
$ app -At -c "UPDATE stock SET bags = 99 WHERE shop_id = 1 AND article_id = 1 RETURNING bags;"
99
$ app -c "DROP TABLE stock;"   # fails
ERROR:  must be owner of table stock
$ app -c "COPY (SELECT 1) TO PROGRAM 'id';"   # fails
ERROR:  permission denied to COPY to or from an external program
DETAIL:  Only roles with privileges of the "pg_execute_server_program" role may COPY to or from an external program.
HINT:  Anyone can COPY to stdout or from stdin. psql's \copy command also works for anyone.
$ DB=trial app -c "SELECT * FROM article;"   # fails
ERROR:  permission denied for table article
$ reader -At -c "SELECT count(*) FROM stock;"; reader -c "DELETE FROM sale;"   # fails
9
ERROR:  permission denied for table sale
```

The fourth is interesting: `shop_app` could get **into** `trial`, because each new database lets everybody in, but found no right for the table. The two lines `REVOKE ... FROM PUBLIC` and `GRANT CONNECT` close that as well.

**B4. Passwords.** Not on the command line (everybody sees it with `ps`), and not in a script. The place for them is a file that only you can read:

```console
$ printf '127.0.0.1:5432:shop:shop_app:practice-app\n' > ~/.pgpass; chmod 600 ~/.pgpass; psql -X -At -h 127.0.0.1 -U shop_app -d shop -c "SELECT current_user;"
shop_app
$ chmod 644 ~/.pgpass; psql -X -w -At -h 127.0.0.1 -U shop_app -d shop -c "SELECT current_user;"   # fails
WARNING: password file "/home/ama/.pgpass" has group or world access; permissions should be u=rw (0600) or less
psql: error: connection to server at "127.0.0.1", port 5432 failed: fe_sendauth: no password supplied
$ rm ~/.pgpass
```

It even refuses the file if others can read it.

**B5. Who can get to the counter?**

```console
$ ss -ltn 'sport = :5432' | cat; pg -At -c "SHOW listen_addresses;" -c "SHOW config_file;" -c "SHOW password_encryption;"
State  Recv-Q Send-Q Local Address:Port Peer Address:PortProcess
LISTEN 0      200        127.0.0.1:5432      0.0.0.0:*
localhost
/etc/postgresql/16/main/postgresql.conf
scram-sha-256
```

Only `127.0.0.1`. **Leave it like that** as long as the program runs on the same machine. If a second machine must get in, it takes three steps, and each one protects by itself: `listen_addresses` with the inner address, one line in `pg_hba.conf` for exactly this machine and this role, one line in the firewall. A database that can be reached from the whole internet is found within hours.

**Try it yourself, round 2.** The accountant wants to see the sales, but not the prices at which we sell. How do you do that? *Hint: a `VIEW` is a stored question, and it can have rights of its own.*

**Answer.**

```console
$ printf '%s\n' "CREATE ROLE shop_books LOGIN PASSWORD 'practice-books';" 'GRANT CONNECT ON DATABASE shop TO shop_books; GRANT USAGE ON SCHEMA public TO shop_books;' 'SET ROLE shop_owner;' 'CREATE VIEW sale_count AS SELECT at::date AS day, shop_id, sum(bags) AS bags FROM sale GROUP BY 1, 2;' 'GRANT SELECT ON sale_count TO shop_books;' | pg -v ON_ERROR_STOP=1 -d shop
$ books() { PGPASSWORD=practice-books psql -X -q -h 127.0.0.1 -U shop_books -d shop "$@"; }; books -At -c "SELECT count(*) FROM sale_count;"; books -c "SELECT * FROM sale;"   # fails
0
ERROR:  permission denied for table sale
```

*A good place to stop.*

### Part C. Both or neither (sitting 3)

**C1. A sale has two parts:** take off the stock, write down the sale. If the power fails in between, one of the two is wrong. A transaction makes one step out of them:

Save this as `003-sell.sql`:

```sql
-- file: 003-sell.sql      One sale: both parts or none
CREATE FUNCTION sell(p_shop text, p_article text, p_bags int) RETURNS bigint
LANGUAGE sql AS $$
  WITH what AS (
    SELECT s.id AS shop_id, a.id AS article_id, a.price FROM shop s, article a WHERE s.name = p_shop AND a.name = p_article
  ), taken AS (
    UPDATE stock k SET bags = k.bags - p_bags FROM what w
     WHERE k.shop_id = w.shop_id AND k.article_id = w.article_id RETURNING w.*
  )
  INSERT INTO sale (shop_id, article_id, bags, price) SELECT shop_id, article_id, p_bags, price FROM taken RETURNING id;
$$;
```

```console
$ (echo 'SET ROLE shop_owner;'; cat 003-sell.sql) | pg -v ON_ERROR_STOP=1 -1 -d shop; app -At -c "SELECT sell('Bo', 'rice', 3);"
1
$ app -c "SELECT sell('Bo', 'rice', 500);"   # fails
ERROR:  new row for relation "stock" violates check constraint "stock_bags_check"
DETAIL:  Failing row contains (2, 1, -403).
CONTEXT:  SQL function "sell" statement 1
$ app -At -F ' ' -c "SELECT 'stock', bags FROM stock WHERE shop_id = 2 AND article_id = 1 UNION ALL SELECT 'sales', count(*) FROM sale;"
stock 97
sales 1
```

97 bags, one sale. The second attempt left **nothing** behind, neither half.

**C2. Two at the same time.** One hand is in the drawer, the other one waits:

```console
$ (printf '%s\n' 'BEGIN;' "UPDATE stock SET bags = bags - 1 WHERE shop_id = 1 AND article_id = 1;" "SELECT pg_sleep(4);" 'COMMIT;' | app > /dev/null) & sleep 1
[1] 3767
$ time app -c "UPDATE stock SET bags = bags - 1 WHERE shop_id = 1 AND article_id = 1;"; wait

real    0m3.035s
user    0m0.054s
sys     0m0.011s
$ time app -At -c "SELECT bags FROM stock WHERE shop_id = 1 AND article_id = 1;"
97

real    0m0.103s
user    0m0.036s
sys     0m0.004s
```

The second one had to wait for about three seconds, until the first one was finished. **Reading never waits.** That is right, and it only becomes bad if somebody opens a transaction and goes for lunch.

**C3. The lunch break.** That is what "nothing moves any more" looks like:

```console
$ (printf '%s\n' 'BEGIN;' "UPDATE stock SET bags = bags - 1 WHERE shop_id = 1 AND article_id = 1;" '\! sleep 60' | app > /dev/null 2>&1) & sleep 1
[1] 3777
$ (app -c "SELECT sell('Freetown', 'rice', 1);" > /dev/null 2>&1 &); (app -c "SELECT sell('Freetown', 'rice', 2);" > /dev/null 2>&1 &); sleep 2
$ pg -d shop -c "SELECT pid, state, wait_event_type AS waits, pg_blocking_pids(pid) AS blocked_by, date_trunc('second', now() - xact_start) AS since, left(query, 42) AS query FROM pg_stat_activity WHERE datname = 'shop' AND pid <> pg_backend_pid() ORDER BY xact_start;"
 pid  |        state        | waits  | blocked_by |  since   |                   query
------+---------------------+--------+------------+----------+--------------------------------------------
 3782 | idle in transaction | Client | {}         | 00:00:03 | UPDATE stock SET bags = bags - 1 WHERE sho
 3792 | active              | Lock   | {3793}     | 00:00:01 | SELECT sell('Freetown', 'rice', 1);
 3793 | active              | Lock   | {3782}     | 00:00:01 | SELECT sell('Freetown', 'rice', 2);
(3 rows)

```

Read it like a detective: the column `blocked_by` leads you from one to the next, until somebody is blocked by nobody. He is the one. His state is `idle in transaction`: he is doing **nothing**, but his hand is in the drawer.

```console
$ P=$(pg -d shop -At -c "SELECT pid FROM pg_stat_activity WHERE state = 'idle in transaction';"); pg -At -c "SELECT pg_terminate_backend($P);"; sleep 1
t
$ pg -d shop -At -c "SELECT count(*) FROM pg_stat_activity WHERE wait_event_type = 'Lock';"; app -At -c "SELECT bags FROM stock WHERE shop_id = 1 AND article_id = 1;"
0
94
```

`pg_cancel_backend` ends the question, `pg_terminate_backend` ends the connection. **Never `kill -9`:** then the whole database believes in an accident and throws everybody out, to check itself. And so that no lunch break can last for hours:

```console
$ pg -c "ALTER ROLE shop_app SET idle_in_transaction_session_timeout = '30s';" -c "ALTER ROLE shop_app SET statement_timeout = '15s';"; pkill -f 'sleep 60'
$ time app -c "SELECT pg_sleep(60);"   # fails
ERROR:  canceling statement due to statement timeout

real    0m15.045s
user    0m0.064s
sys     0m0.012s
```

**C4. The deadlock.** Ama has rice and wants beans. Musa has beans and wants rice:

```console
$ (printf '%s\n' 'BEGIN;' "UPDATE stock SET bags = bags WHERE shop_id = 3 AND article_id = 1;" 'SELECT pg_sleep(1);' "UPDATE stock SET bags = bags WHERE shop_id = 3 AND article_id = 2;" 'COMMIT;' | app > /dev/null 2> ama.txt) & (printf '%s\n' 'BEGIN;' "UPDATE stock SET bags = bags WHERE shop_id = 3 AND article_id = 2;" 'SELECT pg_sleep(1);' "UPDATE stock SET bags = bags WHERE shop_id = 3 AND article_id = 1;" 'COMMIT;' | app > /dev/null 2> musa.txt) & wait; cat ama.txt musa.txt; rm ama.txt musa.txt
[1] 3816
[2] 3817
ERROR:  deadlock detected
DETAIL:  Process 3824 waits for ShareLock on transaction 1367; blocked by process 3825.
Process 3825 waits for ShareLock on transaction 1366; blocked by process 3824.
HINT:  See server log for query details.
CONTEXT:  while updating tuple (0,7) in relation "stock"
```

The storekeeper notices it after one second and sends one of the two away. That is no catastrophe: the program has to try once more. The cure: all take things **in the same order**.

*A good place to stop.*

### Part D. Slow (sitting 4)

**D1. Three hundred thousand sales.**

```console
$ (echo 'SET ROLE shop_owner;'; echo "INSERT INTO sale (at, shop_id, article_id, bags, price) SELECT now() - (n || ' minutes')::interval, 1 + n % 3, 1 + n % 3, 1 + n % 5, 300 + n % 200 FROM generate_series(1, 300000) n ORDER BY n DESC; ANALYZE sale;") | pg -d shop
$ Q="SELECT count(*), sum(bags) FROM sale WHERE at >= now() - interval '1 day'"; pg -d shop -c "EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) $Q;"
                              QUERY PLAN
-----------------------------------------------------------------------
 Finalize Aggregate (actual rows=1 loops=1)
   ->  Gather (actual rows=2 loops=1)
         Workers Planned: 1
         Workers Launched: 1
         ->  Partial Aggregate (actual rows=1 loops=2)
               ->  Parallel Seq Scan on sale (actual rows=721 loops=2)
                     Filter: (at >= (now() - '1 day'::interval))
                     Rows Removed by Filter: 149280
 Planning Time: 0.268 ms
 Execution Time: 23.700 ms
(10 rows)

```

`EXPLAIN ANALYZE` shows how the storekeeper goes about it. `Seq Scan`: he takes **every one** of the 300,000 cards into his hand. `Rows Removed by Filter`: and puts nearly all of them back. Give him a register:

```console
$ (echo 'SET ROLE shop_owner;'; echo 'CREATE INDEX sale_at ON sale (at);') | pg -d shop; pg -d shop -c "EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) $Q;"
                            QUERY PLAN
-------------------------------------------------------------------
 Aggregate (actual rows=1 loops=1)
   ->  Index Scan using sale_at on sale (actual rows=1442 loops=1)
         Index Cond: (at >= (now() - '1 day'::interval))
 Planning Time: 0.567 ms
 Execution Time: 0.184 ms
(5 rows)

$ pg -d shop -At -F ' ' -c "SELECT relname, pg_size_pretty(pg_relation_size(oid)) FROM pg_class WHERE relname IN ('sale', 'sale_at', 'sale_pkey') ORDER BY 1;"
sale 20 MB
sale_at 6600 kB
sale_pkey 6600 kB
```

(`Parallel` and `Workers` mean that he called helpers, because the pile is so large.) Compare the last lines, `Execution Time`. But a register is not free: it takes space, and it must be kept up to date with **each** sale. So not one for each column "to be on the safe side".

**D2. Which question is slow?** Let the database write it down by itself:

```console
$ pg -c "ALTER SYSTEM SET log_min_duration_statement = '200ms';" -c "SELECT pg_reload_conf();" > /dev/null; app -c "SELECT pg_sleep(0.4);" > /dev/null; sleep 1; sudo tail -2 /var/log/postgresql/postgresql-16-main.log
2026-12-31 18:05:41.435 UTC [2971] LOG:  parameter "log_min_duration_statement" changed to "200ms"
2026-12-31 18:05:41.881 UTC [3853] shop_app@shop LOG:  duration: 400.761 ms  statement: SELECT pg_sleep(0.4);
```

`ALTER SYSTEM` writes into `postgresql.auto.conf`, and most settings only need a `reload`. **A few need a restart**, and the database tells you:

```console
$ pg -At -F ' ' -c "SELECT name, setting, unit, context FROM pg_settings WHERE name IN ('shared_buffers', 'work_mem', 'max_connections', 'log_min_duration_statement') ORDER BY 1;"
log_min_duration_statement 200 ms superuser
max_connections 100  postmaster
shared_buffers 16384 8kB postmaster
work_mem 4096 kB user
```

`context = postmaster` means restart. The most important number is `shared_buffers`, his desk: 128 MB after the installation. On a machine that only does this work, a quarter of the memory is a good beginning.

**D3. "Too many clients already."** There are 100 places at the counter. A program that opens connections and never closes them takes all of them:

```console
$ pg -c "ALTER ROLE shop_app CONNECTION LIMIT 5;"; for i in 1 2 3 4 5; do (app -c "SELECT pg_sleep(6);" > /dev/null 2>&1 &); done; sleep 1; app -c "SELECT 1;"   # fails
psql: error: connection to server at "127.0.0.1", port 5432 failed: FATAL:  too many connections for role "shop_app"
$ pg -At -F ' ' -c "SELECT usename, state, count(*) FROM pg_stat_activity WHERE usename IS NOT NULL GROUP BY 1, 2 ORDER BY 3 DESC;"; sleep 6
shop_app active 5
postgres active 1
postgres  1
```

A limit **for each role** protects the others: if the web page goes mad, the cash desks still get in. The cure in the program is called a *connection pool*. Raising `max_connections` to 1000 is none: each place costs memory.

**D4. The space that does not come back.**

```console
$ size() { pg -d shop -At -c "SELECT pg_size_pretty(pg_table_size('sale'));"; }; size; pg -d shop -c "DELETE FROM sale WHERE at < now() - interval '30 days';"; size
20 MB
20 MB
$ pg -d shop -c "VACUUM sale;"; size; pg -d shop -c "VACUUM FULL sale;"; size
20 MB
2888 kB
```

`DELETE` only crosses the cards out. `VACUUM` makes the places free **for new cards**; that happens by itself, `autovacuum`. Only `VACUUM FULL` gives the space back to the disk, but it locks the table for as long as it takes, and it needs the space **once more** while it works. So never on a full disk, and never at eleven in the morning.

*A good place to stop.*

## Project 1: a database from one command (sitting 5)

From now on nobody creates databases by hand. Two tools: one makes the database with its three roles, the other brings the changes (`001-...sql`, `002-...sql`) in, **each exactly once**.

Save this as `make-db.sh`:

```bash
#!/usr/bin/env bash
# file: make-db.sh
# Makes a database with an owner, an app role and a reader. A second run repairs what is missing.
# Usage: sudo make-db.sh NAME [LINUX-USER-OF-THE-APP]
set -euo pipefail
name=${1:-} user=${2:-root}
[[ $name =~ ^[a-z][a-z0-9_]{1,30}$ ]] || { echo "usage: sudo make-db.sh NAME [LINUX-USER]   (small letters, digits, _)" >&2; exit 2; }
case $name in postgres|template0|template1) echo "$name belongs to the database itself" >&2; exit 2 ;; esac
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
id "$user" > /dev/null || exit 2
sql() { (cd / && runuser -u postgres -- psql -X -q -At -v ON_ERROR_STOP=1 "$@"); }
secrets=/etc/kfl-db; install -d -m 755 "$secrets"

role() {      # role NAME LOGIN|NOLOGIN
  if [ "$(sql -c "SELECT count(*) FROM pg_roles WHERE rolname = '$1'")" = 0 ]; then sql -c "CREATE ROLE $1 $2"; echo "role $1"; fi
  sql -c "ALTER ROLE $1 $2 NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS"
}
role "${name}_owner" NOLOGIN; role "${name}_app" LOGIN; role "${name}_read" LOGIN
for r in app read; do
  file=$secrets/${name}_$r.pgpass
  if [ ! -s "$file" ]; then
    (umask 077; echo "127.0.0.1:5432:$name:${name}_$r:$(openssl rand -hex 24)" > "$file")
    # The password goes in over standard input, not as an argument: ps would show it to everybody.
    printf "ALTER ROLE %s PASSWORD '%s';\n" "${name}_$r" "$(cut -d: -f5 "$file")" | sql; echo "password for ${name}_$r in $file"
  fi
done
chown "$user" "$secrets/${name}_app.pgpass"
if [ "$(sql -c "SELECT count(*) FROM pg_database WHERE datname = '$name'")" = 0 ]; then sql -c "CREATE DATABASE $name OWNER ${name}_owner"; echo "database $name"; fi
sql -d "$name" << END
REVOKE ALL ON DATABASE $name FROM PUBLIC;
GRANT CONNECT ON DATABASE $name TO ${name}_app, ${name}_read;
ALTER SCHEMA public OWNER TO ${name}_owner;
REVOKE CREATE ON SCHEMA public FROM PUBLIC;
GRANT USAGE ON SCHEMA public TO ${name}_app, ${name}_read;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO ${name}_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO ${name}_app;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO ${name}_read;
ALTER DEFAULT PRIVILEGES FOR ROLE ${name}_owner GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO ${name}_app;
ALTER DEFAULT PRIVILEGES FOR ROLE ${name}_owner GRANT USAGE, SELECT ON SEQUENCES TO ${name}_app;
ALTER DEFAULT PRIVILEGES FOR ROLE ${name}_owner GRANT SELECT ON TABLES TO ${name}_read;
ALTER ROLE ${name}_app SET idle_in_transaction_session_timeout = '30s';
ALTER ROLE ${name}_app SET statement_timeout = '30s';
ALTER ROLE ${name}_app CONNECTION LIMIT 40;
ALTER ROLE ${name}_read CONNECTION LIMIT 10;
END
echo "$name is ready"
```

Save this as `change-db.sh`:

```bash
#!/usr/bin/env bash
# file: change-db.sh
# Brings all files NNN-*.sql of a folder into a database, in order, each one exactly once.
# Usage: sudo change-db.sh NAME FOLDER
# Exit status: 0 up to date, 1 a file has a mistake (it left nothing behind), 2 wrong use
set -euo pipefail
name=${1:-} dir=${2:-}
[[ $name =~ ^[a-z][a-z0-9_]{1,30}$ && -d $dir ]] || { sed -n '4s/^# //p' "$0" >&2; exit 2; }
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
sql() { (cd / && runuser -u postgres -- psql -X -q -At -v ON_ERROR_STOP=1 -d "$name" "$@"); }
sql << END
SET ROLE ${name}_owner; SET client_min_messages = warning;
CREATE TABLE IF NOT EXISTS done_change (file text PRIMARY KEY, sum text NOT NULL, at timestamptz NOT NULL DEFAULT now());
END
new=0
for f in "$dir"/[0-9][0-9][0-9]-*.sql; do
  [ -e "$f" ] || { echo "no file NNN-*.sql in $dir" >&2; exit 2; }
  base=$(basename "$f"); [[ $base =~ ^[0-9]{3}-[a-z0-9-]+\.sql$ ]] || { echo "bad file name: $base" >&2; exit 2; }
  sum=$(sha256sum < "$f" | cut -c1-64); was=$(sql -c "SELECT sum FROM done_change WHERE file = '$base'")
  if [ "$was" = "$sum" ]; then continue; fi
  if [ -n "$was" ]; then echo "$base was changed AFTER it had been brought in. Never change an old file, write a new one" >&2; exit 1; fi
  # The change and the note about it are one transaction. So one is never there without the other.
  { echo "SET ROLE ${name}_owner;"; cat "$f"; echo ";INSERT INTO done_change (file, sum) VALUES ('$base', '$sum');"; } | sql -1 > /dev/null || { echo "$base has a mistake. It left nothing behind" >&2; exit 1; }
  echo "brought in: $base"; new=$((new + 1))
done
echo "$name is up to date, $new new"
```

```console
$ shellcheck make-db.sh change-db.sh; mkdir changes; cp 00[123]-*.sql changes/
$ sudo bash make-db.sh kfl "$USER"; sudo bash make-db.sh kfl "$USER"; sudo bash change-db.sh kfl changes; sudo bash change-db.sh kfl changes
role kfl_owner
role kfl_app
role kfl_read
password for kfl_app in /etc/kfl-db/kfl_app.pgpass
password for kfl_read in /etc/kfl-db/kfl_read.pgpass
database kfl
kfl is ready
kfl is ready
brought in: 001-tables.sql
brought in: 002-start.sql
brought in: 003-sell.sql
kfl is up to date, 3 new
kfl is up to date, 0 new
$ export PGPASSFILE=/etc/kfl-db/kfl_app.pgpass; psql -X -At -h 127.0.0.1 -U kfl_app -d kfl -c "SELECT sell('Makeni', 'oil', 2);" -c "SELECT bags FROM stock WHERE shop_id = 3 AND article_id = 3;"
1
98
```

Now a change with a mistake in its **second** half, then the repaired one, and then somebody "quickly" edits an old file:

```console
$ printf 'ALTER TABLE article ADD COLUMN unit text NOT NULL DEFAULT %s;\nCREATE TABEL supplier (id int);\n' "'bag'" > changes/004-unit.sql; sudo bash change-db.sh kfl changes   # fails
ERROR:  syntax error at or near "TABEL"
LINE 1: CREATE TABEL supplier (id int);
               ^
004-unit.sql has a mistake. It left nothing behind
$ psql -X -At -h 127.0.0.1 -U kfl_app -d kfl -c "SELECT count(*) FROM information_schema.columns WHERE table_name = 'article' AND column_name = 'unit';"
0
$ sed -i 's/TABEL/TABLE/' changes/004-unit.sql; sudo bash change-db.sh kfl changes; psql -X -At -h 127.0.0.1 -U kfl_app -d kfl -c "SELECT name, unit FROM article ORDER BY id LIMIT 1;" -c "SELECT count(*) FROM supplier;"
brought in: 004-unit.sql
kfl is up to date, 1 new
rice|bag
0
$ echo '-- just a comment' >> changes/002-start.sql; sudo bash change-db.sh kfl changes   # fails
002-start.sql was changed AFTER it had been brought in. Never change an old file, write a new one
```

The column from the first half was **not** there after the mistake. Not every database can do that with `ALTER TABLE`; PostgreSQL can. And the new table `supplier` can be read by the program at once: that was `ALTER DEFAULT PRIVILEGES`.

## Project 2: `db-doctor.sh`

Everything from parts B to D in one look, for the moment when the phone rings:

Save this as `db-doctor.sh`:

```bash
#!/usr/bin/env bash
# file: db-doctor.sh
# Looks at a PostgreSQL server and says what a person must do.   Usage: sudo db-doctor.sh
# Exit status: 0 healthy, 1 something to do
set -uo pipefail
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
sql() { (cd / && runuser -u postgres -- psql -X -q -At -F '|' "$@" 2>&1); }
todo=0; ok() { echo "ok    $*"; }; act() { echo "DO    $*"; todo=$((todo + 1)); }

if ! answer=$(sql -c "SELECT split_part(version(), ' ', 2), date_trunc('second', now() - pg_postmaster_start_time())"); then
  echo "DO    the database does not answer: $(head -1 <<< "$answer")"; pg_lsclusters | tail -n +2
  full=$(df --output=pcent /var/lib/postgresql | tail -1 | tr -dc 0-9); [ "$full" -lt 99 ] || echo "DO    the disk is full. That is probably the reason. Do NOT delete anything in /var/lib/postgresql"
  echo "      sudo tail -20 /var/log/postgresql/*.log"; exit 1; fi
ok "PostgreSQL ${answer%%|*}, running for ${answer#*|}"

IFS='|' read -r used max < <(sql -c "SELECT count(*), current_setting('max_connections') FROM pg_stat_activity WHERE backend_type = 'client backend'")
if [ $((used * 100 / max)) -ge 80 ]; then act "$used of $max connections are taken. Who? SELECT usename, state, count(*) FROM pg_stat_activity GROUP BY 1, 2"; else ok "$used of $max connections"; fi

while IFS='|' read -r pid who db since behind; do [ -n "$pid" ] || continue
  act "process $pid ($who in $db) holds a transaction for $since and does nothing. $behind wait behind it. SELECT pg_terminate_backend($pid)"
done < <(sql -c "SELECT a.pid, a.usename, a.datname, date_trunc('second', now() - a.xact_start), (SELECT count(*) FROM pg_stat_activity b WHERE b.wait_event_type = 'Lock' AND a.datname = b.datname) FROM pg_stat_activity a WHERE a.state LIKE 'idle in transaction%' AND now() - a.state_change > interval '${LUNCH:-60} seconds'")

while IFS='|' read -r pid who db since query; do [ -n "$pid" ] || continue; act "$who in $db has been asking for $since: $query"
done < <(sql -c "SELECT pid, usename, datname, date_trunc('second', now() - query_start), left(regexp_replace(query, '\s+', ' ', 'g'), 70) FROM pg_stat_activity WHERE state = 'active' AND backend_type = 'client backend' AND now() - query_start > interval '${SLOW:-60} seconds'")

while IFS='|' read -r who; do [ -z "$who" ] || act "role $who is all-powerful. Does a program use it?"; done < <(sql -c "SELECT rolname FROM pg_roles WHERE rolsuper AND rolcanlogin AND rolname <> 'postgres'")
weak=$(grep -vE '^[[:space:]]*(#|$)' /etc/postgresql/*/main/pg_hba.conf | grep -wE 'trust|password|md5' | wc -l)
if [ "$weak" -gt 0 ]; then act "$weak line(s) in pg_hba.conf with trust, password or md5. Take scram-sha-256"; else ok "every sign-in is proven"; fi
if ss -ltnH 'sport = :5432' | awk '{print $4}' | grep -vE '^(127\.|\[::1\])' > /dev/null; then act "the database listens to the network. Firewall? pg_hba.conf?"; else ok "it listens on this machine only"; fi

for db in $(sql -c "SELECT datname FROM pg_database WHERE datallowconn AND datname NOT LIKE 'template%'"); do
  while IFS='|' read -r table dead live; do [ -z "$table" ] || act "$db.$table: $dead crossed out rows, $live real ones. Does autovacuum run?"
  done < <(sql -d "$db" -c "SELECT relname, n_dead_tup, n_live_tup FROM pg_stat_user_tables WHERE n_dead_tup > 10000 AND n_dead_tup > n_live_tup")
  while IFS='|' read -r table scans rows; do [ -z "$table" ] || act "$db.$table: read from end to end $scans times, $rows rows. Is an index missing? EXPLAIN ANALYZE"
  done < <(sql -d "$db" -c "SELECT relname, seq_scan, n_live_tup FROM pg_stat_user_tables WHERE n_live_tup > 50000 AND seq_scan > ${SCANS:-50} AND seq_scan > coalesce(idx_scan, 0)")
done
full=$(df --output=pcent /var/lib/postgresql | tail -1 | tr -dc 0-9)
if [ "$full" -ge 85 ]; then act "the disk of the database is $full% full. If it reaches 100, the database STOPS"; else ok "disk $full% full; largest database: $(sql -c "SELECT datname || ' ' || pg_size_pretty(pg_database_size(datname)) FROM pg_database ORDER BY pg_database_size(datname) DESC LIMIT 1")"; fi
[ "$todo" = 0 ] || { echo "----"; echo "$todo thing(s) to do"; exit 1; }
```

```console
$ shellcheck -e SC2126 db-doctor.sh; sudo bash db-doctor.sh
ok    PostgreSQL 16.16, running for 00:00:46
ok    1 of 100 connections
ok    every sign-in is proven
ok    it listens on this machine only
ok    disk 37% full; largest database: shop 12 MB
$ pg -c "CREATE ROLE webmaster SUPERUSER LOGIN;"; pg -d shop -c "DROP INDEX sale_at;" -c "INSERT INTO sale (at, shop_id, article_id, bags, price) SELECT now() - (n || ' minutes')::interval, 1, 1, 1, 450 FROM generate_series(1, 90000) n; ANALYZE sale;"; for i in $(seq 60); do echo "$Q;"; done | pg -d shop > /dev/null
$ (printf '%s\n' 'BEGIN;' "UPDATE stock SET bags = bags WHERE shop_id = 1;" '\! sleep 8' | app > /dev/null 2>&1) & sleep 1; (app -c "UPDATE stock SET bags = bags WHERE shop_id = 1;" > /dev/null 2>&1 &); sleep 2; sudo LUNCH=1 bash db-doctor.sh   # fails
[1] 4318
ok    PostgreSQL 16.16, running for 00:00:52
ok    3 of 100 connections
DO    process 4323 (shop_app in shop) holds a transaction for 00:00:03 and does nothing. 1 wait behind it. SELECT pg_terminate_backend(4323)
DO    role webmaster is all-powerful. Does a program use it?
ok    every sign-in is proven
ok    it listens on this machine only
DO    shop.sale: read from end to end 71 times, 133202 rows. Is an index missing? EXPLAIN ANALYZE
ok    disk 37% full; largest database: shop 19 MB
----
3 thing(s) to do
$ wait; pg -c "DROP ROLE webmaster;"; sudo systemctl stop postgresql@16-main; sudo bash db-doctor.sh; echo "status $?"; sudo systemctl start postgresql@16-main
DO    the database does not answer: psql: error: connection to server on socket "/var/run/postgresql/.s.PGSQL.5432" failed: No such file or directory
16  main    5432 down   postgres /var/lib/postgresql/16/main /var/log/postgresql/postgresql-16-main.log
      sudo tail -20 /var/log/postgresql/*.log
status 1
```

*A good place to stop.*

### Part E. The logs (sitting 6)

**E1. The journal has a number.**

```console
$ journalctl --disk-usage; grep -E 'SystemMaxUse|MaxRetention' /etc/systemd/journald.conf
Archived and active journals take up 16.0M in the file system.
#SystemMaxUse=
#MaxRetentionSec=
$ sudo mkdir -p /etc/systemd/journald.conf.d; printf '[Journal]\nSystemMaxUse=200M\nMaxRetentionSec=1month\n' | sudo tee /etc/systemd/journald.conf.d/kfl.conf > /dev/null; sudo systemctl restart systemd-journald; systemd-analyze cat-config systemd/journald.conf | grep -E '^(System|MaxRet)'
SystemMaxUse=200M
MaxRetentionSec=1month
```

**E2. The files: `logrotate`.** Once a day it goes through its rules, and moves `x.log` to `x.log.1`, `x.log.1` to `x.log.2`, and so on. What falls off at the end is gone.

```console
$ cat /etc/logrotate.d/postgresql-common; systemctl list-timers logrotate --no-pager --no-legend | awk '{print $(NF-1), "next:", $1, $2, $3}'
/var/log/postgresql/*.log {
       weekly
       rotate 10
       copytruncate
       delaycompress
       compress
       notifempty
       missingok
       su root root
}
logrotate.timer next: Fri 2027-01-01 00:00:00
```

| Word | Means |
|---|---|
| `daily`, `weekly` | how often at most |
| `rotate 10` | keep ten old ones |
| `size 50M` | only when it is larger than that |
| `maxsize 50M` | on its day, **or earlier** if it is larger |
| `compress`, `delaycompress` | pack, but not the youngest one yet |
| `missingok`, `notifempty` | no complaint if it is missing or empty |
| `create 640 USER GROUP` | make a new, empty file with these rights |
| `copytruncate` | copy, and empty the original |
| `postrotate ... endscript` | tell the program |

**E3. The program that holds on.** Here is the trap, and you know it from chapter 5. A program that has its log file open does not write to a **name** but to the open file:

Save this as `chatty.sh`:

```bash
#!/usr/bin/env bash
# file: chatty.sh      Writes ten lines per second, and opens its log only once. HUP makes it open the log again.
log=${1:?"usage: chatty.sh LOGFILE"}
open_log() { exec 3>> "$log"; }
trap open_log HUP; open_log
while :; do echo "$(date '+%F %T') somebody bought something" >&3; sleep 0.1; done
```

```console
$ shellcheck chatty.sh; sudo install -d -o "$USER" /var/log/chatty; bash chatty.sh /var/log/chatty/app.log & sleep 1
[1] 4495
$ printf '/var/log/chatty/*.log {\n    su %s %s\n    rotate 3\n    size 1\n    create 640 %s %s\n}\n' "$USER" "$USER" "$USER" "$USER" > rule.conf; sudo cp rule.conf /etc/logrotate.d/chatty; sudo logrotate -v /etc/logrotate.d/chatty 2>&1 | grep -E 'renaming|creating|log needs'
  log needs rotating
renaming /var/log/chatty/app.log.3 to /var/log/chatty/app.log.4 (rotatecount 3, logstart 1, i 3),
renaming /var/log/chatty/app.log.2 to /var/log/chatty/app.log.3 (rotatecount 3, logstart 1, i 2),
renaming /var/log/chatty/app.log.1 to /var/log/chatty/app.log.2 (rotatecount 3, logstart 1, i 1),
renaming /var/log/chatty/app.log to /var/log/chatty/app.log.1
creating new /var/log/chatty/app.log mode = 0640 uid = 1000 gid = 1000
$ sleep 1; wc -l /var/log/chatty/*
  0 /var/log/chatty/app.log
 20 /var/log/chatty/app.log.1
 20 total
```

`app.log` is empty, and `app.log.1` goes on growing. If it is deleted one day, the program writes into a file that no longer has a name, and the disk fills up with nothing to be seen. Two ways out:

```console
$ sudo sed -i 's|^}|    postrotate\n        pkill -HUP -f "^bash chatty.sh"\n    endscript\n}|' /etc/logrotate.d/chatty; sudo logrotate -f /etc/logrotate.d/chatty; sleep 1; wc -l /var/log/chatty/* | head -3
  10 /var/log/chatty/app.log
   0 /var/log/chatty/app.log.1
  20 /var/log/chatty/app.log.2
$ sudo sed -i '/postrotate/,/endscript/d; s/create.*/copytruncate/' /etc/logrotate.d/chatty; sudo logrotate -f /etc/logrotate.d/chatty; sleep 1; wc -l /var/log/chatty/* | head -3
   9 /var/log/chatty/app.log
  10 /var/log/chatty/app.log.1
   0 /var/log/chatty/app.log.2
```

| Way | Good | Bad |
|---|---|---|
| tell the program (`HUP`, `reload`) | nothing is lost | the program must know it |
| `copytruncate` | works with every program | a few lines between copying and emptying are lost, and for a moment you need double the space |

Best of all: the program writes to standard output, systemd puts it into the journal, and there is one number for everything.

**E4. Test a rule.** `-d` only talks, `-f` does it now, and the memory of `logrotate` stands in a file:

```console
$ kill %1 2>/dev/null; sudo logrotate -d /etc/logrotate.d/nginx 2>&1 | grep -E 'rotating pattern|considering' | head -3; sudo grep -E 'chatty|postgres' /var/lib/logrotate/status | cut -c1-90
"/var/log/chatty/app.log" 2026-12-31-18:6:10
$ sudo chmod 666 /etc/logrotate.d/chatty; sudo logrotate -d /etc/logrotate.d/chatty 2>&1 | grep -iE 'error|ignor' | head -2; sudo chmod 644 /etc/logrotate.d/chatty
error: Ignoring /etc/logrotate.d/chatty because it is writable by group or others.
```

A rule with wrong rights is **left out**, and only the journal knows.

*A good place to stop.*

## Project 3, on your own: the number for Sorie (sitting 7)

"How large can all the logs on this server become together, at the very most?" Write `log-guard.sh`. It

1. finds all log files below `/var/log` and `/srv`, also those that no rule covers
2. says for each one which rule covers it, and what the rule allows **at most**: (`rotate` + 1) times the size at which it is moved. If a rule only knows `weekly` and no size, then there is **no** upper limit, and that is what it says
3. finds files that are held open although they have been moved or deleted
4. adds up everything, together with the journal, and prints **one number**, or says honestly why there is none
5. ends with 1 as long as there is a log without a limit

Then bring your machine to 0. Plan three hours. *Hint: `logrotate -d /etc/logrotate.conf` prints which rule considers which file. Is there an easier way than to read the rules yourself?*

## Solution

Save this as `log-guard.sh`:

```bash
#!/usr/bin/env bash
# file: log-guard.sh
# How large can all logs together become?   Usage: sudo log-guard.sh [FOLDER...]
# Exit status: 0 everything has a limit, 1 at least one log has none
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "please run with sudo" >&2; exit 2; }
[ $# -gt 0 ] || set -- /var/log /srv
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT

# 1. Read the rules ourselves: a list of  FILE <tab> RULE <tab> ROTATE <tab> SIZE-IN-BYTES (0 = no size)
bytes() { local n=${1%[kMG]}; case $1 in *k) echo $((n * 1024)) ;; *M) echo $((n * 1048576)) ;; *G) echo $((n * 1073741824)) ;; *) echo "$n" ;; esac; }
shopt -s nullglob
for rule in /etc/logrotate.d/*; do
  if [ -n "$(find "$rule" -perm /022)" ]; then echo "IGNORED  $rule: others may write to it, so logrotate leaves it out"; continue; fi
  # one line for each block:  patterns | rotate | size
  sed 's/#.*//' "$rule" | awk '
    !inside { head = head " " $0; if (/\{/) { sub(/\{.*/, "", head); gsub(/["\t]/, " ", head); inside = 1; r = 0; s = 0 }; next }
    /^[[:space:]]*(post|pre)rotate/ { script = 1 } /endscript/ { script = 0; next } script { next }
    $1 == "rotate" { r = $2 } $1 == "size" || $1 == "maxsize" { s = $2; if (s == "=") s = $3 }
    /\}/ { print head "|" r "|" s; head = ""; inside = 0 }' > "$work/blocks"
  while IFS='|' read -r patterns r s; do
    for p in $patterns; do
      case $p in /*) ;; *) continue ;; esac
      for f in $p; do printf '%s\t%s\t%s\t%s\n' "$f" "$(basename "$rule")" "$r" "$(bytes "$s")"; done
    done
  done < "$work/blocks"
done > "$work/rules.all"
grep '^IGNORED' "$work/rules.all" || true; grep -v '^IGNORED' "$work/rules.all" > "$work/rules" || true

# 2. All logs that are there. Old, moved ones (x.log.1, x.log.2.gz) belong to their rule; the journal has its own number
total=0 without=0
while IFS= read -r -d '' f; do
  now=$(stat -c %s "$f"); line=$(awk -F '\t' -v f="$f" '$1 == f {print; exit}' "$work/rules")
  if [ -z "$line" ]; then
    if [ -n "$(find "$f" -mmin -10080)" ]; then printf 'NO RULE   %-44s now %s\n' "$f" "$(numfmt --to=iec "$now")"; without=$((without + 1)); fi; continue; fi
  IFS=$'\t' read -r _ rule r s <<< "$line"
  if [ "$s" = 0 ]; then printf 'NO SIZE   %-44s rule %s keeps %s, each as large as it likes\n' "$f" "$rule" "$((r + 1))"; without=$((without + 1))
  else total=$((total + (r + 1) * s)); [ -z "${VERBOSE:-}" ] || printf 'ok        %-44s at most %s\n' "$f" "$(numfmt --to=iec $(((r + 1) * s)))"; fi
done < <(find "$@" -type f \( -name '*.log' -o -path '/var/log/*' ! -name '*.*' \) ! -path '/var/log/journal/*' ! -name lastlog ! -name wtmp ! -name btmp ! -name faillog -print0 | sort -z)

# 3. Moved or deleted, but still being written to
while read -r pid fd name; do printf 'HELD      process %s (%s) still writes to %s\n' "$pid" "$(ps -o comm= -p "$pid")" "$name"; without=$((without + 1)); : "$fd"
done < <(find /proc/[0-9]*/fd -type l -printf '%h %f %l\n' 2> /dev/null | awk '{split($1, a, "/"); f = $3; if (f ~ /^\/(var\/log|srv)\/.*(\.log\.[0-9]+$)/ || (f ~ /^\/(var\/log|srv)\//  && $4 == "(deleted)")) print a[3], $2, f}' | sort -u)

journal=$(systemd-analyze cat-config systemd/journald.conf | sed -n 's/^SystemMaxUse=//p' | tail -1)
if [ -n "$journal" ]; then total=$((total + $(bytes "$journal"))); else echo "NO SIZE   the journal: 10 percent of the disk, at most 4G"; without=$((without + 1)); fi
echo "----"
echo "with a limit: at most $(numfmt --to=iec "$total") together. On the disk now: $(du -shc /var/log 2> /dev/null | tail -1 | cut -f1)"
if [ "$without" -gt 0 ]; then echo "but $without without a limit, so there is NO upper number"; exit 1; fi
echo "That is the number: $(numfmt --to=iec "$total")"
```

```console
$ shellcheck -e SC2044 log-guard.sh; echo hello | sudo tee /srv/forgotten.log > /dev/null; bash chatty.sh /var/log/chatty/app.log & sleep 1; sudo sed -i 's/copytruncate/create/' /etc/logrotate.d/chatty; sudo logrotate -f /etc/logrotate.d/chatty; sleep 1; sudo bash log-guard.sh   # fails
[1] 4620
NO RULE   /srv/forgotten.log                           now 6
NO SIZE   /var/log/alternatives.log                    rule alternatives keeps 13, each as large as it likes
NO SIZE   /var/log/apt/history.log                     rule apt keeps 13, each as large as it likes
NO SIZE   /var/log/apt/term.log                        rule apt keeps 13, each as large as it likes
NO SIZE   /var/log/auth.log                            rule rsyslog keeps 5, each as large as it likes
NO RULE   /var/log/bootstrap.log                       now 97K
NO RULE   /var/log/dmesg                               now 0
NO SIZE   /var/log/dpkg.log                            rule dpkg keeps 13, each as large as it likes
NO SIZE   /var/log/postgresql/postgresql-16-main.log   rule postgresql-common keeps 11, each as large as it likes
NO SIZE   /var/log/syslog                              rule rsyslog keeps 5, each as large as it likes
NO SIZE   /var/log/ubuntu-advantage.log                rule ubuntu-pro-client keeps 7, each as large as it likes
NO SIZE   /var/log/unattended-upgrades/unattended-upgrades-shutdown.log rule unattended-upgrades keeps 7, each as large as it likes
HELD      process 4620 (bash) still writes to /var/log/chatty/app.log.1
HELD      process 4784 () still writes to /var/log/chatty/app.log.1
----
with a limit: at most 201M together. On the disk now: 17M
but 14 without a limit, so there is NO upper number
```

Read the list from top to bottom. Most of Ubuntu's own rules have no size at all! They say `weekly` and trust that a week is never very large. That trust filled the disk in June. One line for all of them does not exist, because each rule stands for itself, but this is quickly done:

```console
$ kill %1; sudo sed -i 's/size 1$/maxsize 5M/; s/^    create.*/    copytruncate/' /etc/logrotate.d/chatty; sudo rm /srv/forgotten.log
$ for f in /etc/logrotate.d/*; do sudo grep -qE '^\s*(max)?size' "$f" || sudo sed -i 's/^\(\s*\)rotate .*/&\n\1maxsize 20M/' "$f"; done; sudo logrotate -d /etc/logrotate.conf 2>&1 | grep -ciE '^error'   # fails
0
$ sudo bash log-guard.sh   # fails
NO RULE   /var/log/bootstrap.log                       now 97K
NO RULE   /var/log/dmesg                               now 0
----
with a limit: at most 2.0G together. On the disk now: 17M
but 2 without a limit, so there is NO upper number
```

Is there still a file without a rule? Then write one for it: that is the last step, and it looks different on each machine. On ours:

```console
$ sudo bash log-guard.sh | awk '/^NO RULE/ {print $3}' > open.txt; if [ -s open.txt ]; then { cat open.txt; printf '{\n    weekly\n    rotate 4\n    maxsize 5M\n    compress\n    missingok\n    copytruncate\n}\n'; } | sudo tee /etc/logrotate.d/kfl-rest > /dev/null; fi; rm open.txt; sudo bash log-guard.sh
----
with a limit: at most 2.0G together. On the disk now: 17M
That is the number: 2.0G
$ sudo install -D -m 755 log-guard.sh /usr/local/bin/log-guard; printf '[Timer]\nOnCalendar=hourly\n' | (sudo mkdir -p /etc/systemd/system/logrotate.timer.d && sudo tee /etc/systemd/system/logrotate.timer.d/kfl.conf > /dev/null); sudo systemctl daemon-reload; systemctl cat logrotate.timer | grep OnCalendar
OnCalendar=daily
OnCalendar=hourly
```

**There is the number for Sorie.** And the last command is the one that people forget: `maxsize` is only looked at when `logrotate` **runs**. Once a day it can be too late: 50 MB per minute make 70 GB. So it now runs every hour. Between two runs a log can still grow. An honest answer to Sorie names that, too.

**Compare with yours.** Does your tool find files without a rule? The rules that are ignored because of their rights? The files that are still being held?

## Hand in

```console
$ sudo rm -f /etc/logrotate.d/chatty; sudo rm -rf /var/log/chatty; rm -f stock.txt rule.conf roles.sql; pg -c 'DROP DATABASE trial;' -c 'DROP DATABASE shop;' -c 'DROP ROLE shop_books;' -c 'DROP ROLE shop_read;' -c 'DROP ROLE shop_app;' -c 'DROP ROLE shop_owner;'
$ git -C . init -q -b main; git config user.name "Ama Kamara"; git config user.email "ama@example.org"; rm 00[123]-*.sql; sed -i '$d' changes/002-start.sql; printf '%s\n' '# Database and logs' '' '- `make-db.sh`: database with owner, app and reader' '- `change-db.sh`, `changes/`: each change exactly once' '- `db-doctor.sh`: what must be done when the phone rings' '- `log-guard.sh`: how large can all logs become?' '' 'No password is in Git. They stand in `/etc/kfl-db/` on the server.' > README.md; git add -A; git commit -qm "Database: roles, changes, doctor. Logs: one number"; git ls-files
README.md
change-db.sh
changes/001-tables.sql
changes/002-start.sql
changes/003-sell.sql
changes/004-unit.sql
chatty.sh
db-doctor.sh
log-guard.sh
make-db.sh
```

Add `RIGHTS.md`: a table with your three roles, what each may do, and **the command with which you proved it**. This is piece 23 of your portfolio.

## Common mistakes

| You see | Why | Do |
|---|---|---|
| `role "ama" does not exist` | the database has its own users | `sudo -u postgres psql`, or a role |
| `Peer authentication failed` | over the socket the Linux name must be the same | `-h 127.0.0.1` and a password |
| `permission denied for table` after a change | the new table belongs to somebody else | `ALTER DEFAULT PRIVILEGES`, changes only as the owner |
| nothing moves | somebody is `idle in transaction` | `pg_blocking_pids`, C3 |
| `too many clients already` | connections are never given back | limit per role, pool |
| slow since a few weeks | the table grew, no index | `EXPLAIN ANALYZE` |
| `No space left on device`, the database is down | logs or WAL filled the disk | make space **elsewhere**. Never delete in `pg_wal` |
| the log is empty, the old one grows | the program holds it | `postrotate` or `copytruncate` |

## Go deeper

**MySQL and MariaDB.** You will meet them as often. The words differ (`SHOW PROCESSLIST` instead of `pg_stat_activity`, `mysql_secure_installation`), the three roles, the lunch break and the index are the same.

**Backups.** `pg_dump kfl > kfl.sql` writes the whole database as SQL. **Copying the folder `/var/lib/postgresql` while the database is running gives a broken backup**, even if it looks good. Chapter 9 is about nothing else.

**A database in the cloud.** Many companies rent the database (RDS, Cloud SQL). Then somebody else does the installation, the updates and the backups. Roles, indexes, transactions and connections remain your business. This lesson is worth the same there.

**All logs in one place.** From about five servers on you do not want to sign in to each of them. Then they are collected: Loki, Elasticsearch, Graylog, or simply `systemd-journal-remote`. The limits on each single machine stay necessary, because the collector can fail, too.

## Check yourself

1. Why did the file lose sales, and the database not?
2. What does `ON_ERROR_STOP=1 -1` do?
3. Name the three roles, and what the program must never be.
4. What does `ALTER DEFAULT PRIVILEGES` do, and when do you notice that it is missing?
5. Somebody is `idle in transaction`. Why is that bad, and what do you do?
6. `DELETE` has deleted half of the table. Why is the disk not emptier?
7. Why does a program go on writing into `app.log.1`?
8. Why is `weekly` alone no limit?

**Answers.** 1: read, calculate, write are three steps for the file and one for the database (watch). 2: stop at the first mistake and undo everything (A3). 3: owner, app, reader; never `postgres` (B1). 4: rights for future tables; after the first change (B2). 5: his locks stay, others wait; find with `pg_blocking_pids`, end the connection, set a time limit (C3). 6: crossed out, not removed; `VACUUM` makes it usable again (D4). 7: it writes to the open file, not to the name (E3). 8: a week can be as large as it likes (project 3).

Six or more right: go on. Fewer: repeat the part named in the brackets.

## Your variation

- **Easy.** `sell` shall also work for several articles at once: one receipt, all or nothing. *Hint: two `SELECT sell(...)` in one `BEGIN ... COMMIT`.*
- **Medium.** Every night write a report into a table: sales per shop and article of the day. A timer from chapter 7, with the role `kfl_app`. *Hint: `INSERT ... SELECT ... GROUP BY`, and `ON CONFLICT DO UPDATE`, so that it may run twice.*
- **Hard.** A second machine (network from chapter 6) may get in with the role `kfl_read`, and only that one. Write the test first: five attempts that must fail, and one that must work. *Hint: `hostssl` in `pg_hba.conf`.*

## Quick reference

| I want | Way |
|---|---|
| in as the all-powerful | `sudo -u postgres psql` |
| in as the program | `PGPASSFILE=... psql -h 127.0.0.1 -U kfl_app -d kfl` |
| run a file safely | `psql -v ON_ERROR_STOP=1 -1 -d NAME < file.sql` |
| who blocks whom? | `SELECT pid, state, pg_blocking_pids(pid), query FROM pg_stat_activity;` |
| end a connection | `SELECT pg_terminate_backend(PID);` |
| why slow? | `EXPLAIN ANALYZE SELECT ...;` |
| settings into force | `SELECT pg_reload_conf();` |
| test a rotation | `sudo logrotate -d /etc/logrotate.d/NAME` |
| limit the journal | `SystemMaxUse=200M` |

## Workplace note

As the administrator of a database you hold the most valuable thing that a company has. Two habits make you trustworthy. **First:** you never look into data that you do not need for your work, not even "just out of interest" at the salaries. If you must look, tell somebody. **Second:** before every change by hand you type `BEGIN;`, and you say aloud what you expect: "This will change three rows." If the database answers `UPDATE 48211`, you type `ROLLBACK;`, breathe out, and nobody ever hears about it.
