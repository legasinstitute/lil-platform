# Crypto exercises (practice files only)

1. Hashing: `sha256sum a.txt b.txt c.txt`; edit one character in b.txt; hash again; compare.
2. age: `sudo apt install age`; `age-keygen -o me.key`; share only the public key line (age1...);
   `age -r <their public key> -o msg.txt.age msg.txt`; `age -d -i me.key -o out.txt received.age`.
3. Signatures: `ssh-keygen -t ed25519 -f lilsign -N ""` (practice key, no passphrase, never reuse);
   `ssh-keygen -Y sign -f lilsign -n file report.txt`; create allowed_signers with your public key;
   `ssh-keygen -Y verify -f allowed_signers -I you@example -n file -s report.txt.sig < report.txt`;
   edit report.txt and verify again.
4. Python: compare `hashlib.sha256(b"Kfl2026!").hexdigest()` for two users, then with `secrets.token_hex(16)` salts.
   Note: real systems use bcrypt or Argon2 (slow), not plain SHA-256.
