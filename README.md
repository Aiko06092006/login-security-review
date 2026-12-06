# Login Page Security Review

**NV ProjectLab | Cybersecurity Interview Task**  
**Scope:** local login application, three security weaknesses, risk assessment, remediation, and a corrected implementation.

> All intentionally vulnerable code is for a local training lab only. Do not expose it to the internet or use it against systems without explicit authorization.

## 1. Project overview

This repository contains a minimal Flask + SQLite login application in two versions:

- `vulnerable/` demonstrates SQL injection, weak password storage (unsalted MD5), and missing brute-force protection.
- `fixed/` demonstrates parameterized SQL, salted adaptive password hashing, and per-IP/per-username rate limiting.
- `tests/` contains automated checks for the corrected implementation.

The task permits either a self-written minimal login page or a vulnerable training application. This project uses a self-written local application. No claim is made that DVWA, Burp Intruder, CrackStation, or a real external target was tested.

## 2. Test environment and setup

- Python 3.10+ recommended
- Flask 3.x
- SQLite (included with Python)
- Localhost only (`127.0.0.1`)

Create and activate a virtual environment, then install dependencies:

```bash
python -m venv .venv
# Linux / macOS
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Run the intentionally vulnerable version

```bash
python vulnerable/init_db.py
python vulnerable/app.py
```

Open `http://127.0.0.1:5001/login`. Demo credentials: `admin` / `password`. This version is deliberately unsafe and must remain local.

### Run the corrected version

Stop the vulnerable server, then run:

```bash
python fixed/init_db.py
python fixed/app.py
```

Open `http://127.0.0.1:5000/login`. Demo credentials: `admin` / `password`.

## 3. Findings and risk assessment

| # | Vulnerability | Risk | Why it matters |
|---|---|---|---|
| 1 | SQL Injection | Critical | Untrusted username input is concatenated into SQL, which can alter query logic and bypass authentication or expose records. |
| 2 | Weak password storage (unsalted MD5) | Critical | MD5 is unsuitable for password storage; fast unsalted hashes are vulnerable to offline guessing and precomputed attacks after a database leak. |
| 3 | Missing brute-force protection | High | Unlimited password guesses allow automated credential guessing and password spraying without application-level throttling. |

Risk ratings are qualitative assessments for this demonstration, not the output of a formal audit.

## 4. How the weaknesses are demonstrated locally

### 4.1 SQL Injection

In the vulnerable version, `username` is inserted directly into the SQL statement. For a local-only demonstration, submit this username with any password:

```text
' OR 1=1 -- 
```

The SQL comment causes the password condition to be ignored in the vulnerable query. In the corrected version, the same string is treated as a literal username because the query uses a bound parameter.

### 4.2 Weak password storage

The vulnerable initializer stores `MD5(password)` without a salt. The corrected initializer uses Werkzeug's `generate_password_hash` with the `scrypt` method, which generates a salted, adaptive password hash. Passwords are verified using `check_password_hash`; they are not decrypted.

### 4.3 Missing brute-force protection

The vulnerable version has no attempt tracking. The corrected demo tracks failed attempts by `(IP address, username)` and returns HTTP `429` after five failures within a 60-second window. A successful login clears that key's failure history.

## 5. Remediation details

### Fix 1: parameterized SQL

```python
conn.execute(
    "SELECT id, username, password_hash FROM users WHERE username = ?",
    (username,),
)
```

Never build SQL statements by concatenating untrusted input.

### Fix 2: adaptive salted password hashing

```python
from werkzeug.security import generate_password_hash, check_password_hash

password_hash = generate_password_hash(password, method="scrypt")
valid = check_password_hash(password_hash, submitted_password)
```

Use a password-hashing function designed for this purpose, such as Argon2id, scrypt, or bcrypt, with appropriate parameters. Do not use plain MD5 or SHA-1 for password storage.

### Fix 3: rate limiting

The demonstration allows five failed attempts per IP/username pair in a rolling 60-second window, then responds with `429 Too Many Requests`. It avoids a global account lockout, which could let an attacker deny service to a victim by deliberately entering wrong passwords.

## 6. Thought question: 1,000 password attempts per minute

1,000 attempts/minute is about 16.7 attempts/second. I would use layered controls:

1. Apply a rate limit per IP and per account identifier, with shared storage (for example Redis) so limits work across multiple application instances.
2. Use progressive delays or temporary throttling after repeated failures rather than permanently locking the account.
3. Add CAPTCHA or another risk-based challenge only after suspicious activity, not for every normal login.
4. Monitor failed-login patterns and alert on distributed password spraying.
5. Support MFA and notify users about suspicious sign-in activity.
6. Return generic authentication errors so the login page does not reveal whether an account exists.

This reduces automated guessing while avoiding unnecessary friction for legitimate users. IP-only limits are insufficient because attackers can distribute attempts across many addresses; account-only hard lockouts can be abused for denial of service.

## 7. Automated verification

Run the tests from the repository root:

```bash
python -m unittest discover -s tests -v
```

The tests check successful login, rejected invalid credentials, rejection of a SQL-injection-style username, and rate limiting after repeated failures.

## 8. Before / after summary

| Area | Vulnerable version | Corrected version |
|---|---|---|
| SQL | String concatenation | Parameterized query |
| Password storage | Unsalted MD5 | Salted scrypt hash |
| Repeated failures | No limit | 5 failures / 60 seconds per IP + username (demo) |

## 9. Limitations and production recommendations

The in-memory rate limiter is intentionally simple for a small local demonstration. It resets when the process restarts and is not shared between workers. A production system should use Redis or another shared rate-limit store, HTTPS, CSRF protection where applicable, secure session-cookie settings, MFA, centralized logging, and tested operational controls. The built-in Flask development server is not for production.

## 10. Conclusion

The project demonstrates three common login weaknesses, assigns risk levels, and provides a corrected implementation with code-level mitigations. The corrected version is accompanied by automated tests so the core security behavior can be checked locally.
