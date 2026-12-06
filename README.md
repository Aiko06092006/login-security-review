# Login Page Security Review — NV ProjectLab Cybersecurity Interview Task

## Project overview

This project reviews a deliberately vulnerable DVWA installation running in a local Kali Linux lab. The practical evidence covers brute-force behavior, weak password hashes, and SQL injection. Each finding includes its risk, observed result, and a remediation recommendation.

## Test environment

- **Application:** Damn Vulnerable Web Application (DVWA)
- **Deployment:** Docker on Kali Linux
- **Local URL:** `http://127.0.0.1:8080`
- **DVWA security level:** Low
- **Tools:** Burp Suite Community Edition, MariaDB CLI, CrackStation, Firefox
- **Scope:** Local lab only. No external production systems were tested.

### Environment evidence

![DVWA container running](screenshots/01-dvwa-container-running.jpg)

![DVWA security level set to Low](screenshots/02-dvwa-security-level-low.jpg)

![Burp Proxy listener](screenshots/03-burp-proxy-listener.jpg)

![Firefox proxy configuration](screenshots/04-firefox-proxy-settings.jpg)

## Findings

### 1. Missing brute-force protection

**Risk: High**

The DVWA Brute Force module was tested with Burp Intruder against the local lab. The captured results show multiple guesses receiving HTTP 200 responses and no visible rate-limit or temporary lockout response. The response length for the `password` payload differs from the other attempts, which was used as an indicator during the exercise.

**Evidence:**

![Brute Force request captured in Burp](screenshots/05-bruteforce-page.jpg)

![Burp Intruder payload positions](screenshots/06-bruteforce-intruder-setup.jpg)

![Captured Brute Force request](screenshots/07-bruteforce-request-view.jpg)

![Burp Intruder results](screenshots/08-bruteforce-intruder-results.jpg)

**Remediation:** apply rate limits per account and per IP, add progressive delays, require CAPTCHA only after suspicious activity, use MFA, and monitor failed-login patterns. Avoid permanent account lockouts that attackers could abuse for denial of service.

### 2. Weak password storage

**Risk: Critical**

The DVWA `users` table contains unsalted MD5 hashes. The MariaDB output shows the usernames and stored hash values. The CrackStation screenshot shows the hash `5f4dcc3b5aa765d61d8327deb882cf99` matching the password `password`.

**Evidence:**

![Stored password hashes in MariaDB](screenshots/09-weak-password-storage-mariadb.jpg)

![MD5 hash recovered by CrackStation](screenshots/10-weak-password-storage-crackstation.jpg)

**Remediation:** never store plaintext passwords or fast general-purpose hashes such as MD5. Use a password hashing scheme such as Argon2id, scrypt, or bcrypt, with a unique salt per password and appropriately tuned cost parameters.

### 3. SQL Injection

**Risk: Critical**

The DVWA SQL Injection module returned multiple records when the boolean-based input was submitted. A UNION-based test displayed usernames and password hashes from the local training database, demonstrating that untrusted input was being interpreted as SQL syntax.

**Evidence:**

![SQL Injection boolean-based result](screenshots/11-sqli-or-1-1.jpg)

![SQL Injection UNION result showing user hashes](screenshots/12-sqli-union-user-hash-dump.jpg)

**Remediation:** use parameterized queries/prepared statements. Never concatenate user-controlled values into SQL strings. Apply least-privilege database permissions and avoid exposing database errors to end users.

Example:

```python
cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
```

## Risk assessment

| Finding | Risk | Reason |
|---|---|---|
| Missing brute-force protection | High | Repeated guesses were accepted without visible throttling or lockout. |
| Weak password storage (unsalted MD5) | Critical | A database disclosure can allow fast offline password recovery. |
| SQL Injection | Critical | Input manipulation exposed records and password hashes from the lab database. |

## Brute-force protection strategy: 1,000 attempts per minute

1,000 attempts per minute is approximately 16.7 requests per second. I would combine per-account and per-IP limits, progressive backoff, temporary rather than permanent lockout, risk-based CAPTCHA, MFA, generic authentication errors, and centralized monitoring. A shared rate-limit store such as Redis is required for multi-worker deployments. Account-based controls matter because an attacker can rotate IP addresses; IP-only limits are not sufficient. The goal is to slow automated guessing while keeping normal sign-ins frictionless.

## Remediation and corrected version

The repository includes a Flask demonstration of a vulnerable login flow and a corrected flow. The corrected implementation should use parameterized SQL, a modern salted password hash (such as scrypt/Argon2id/bcrypt), and shared rate limiting in a production deployment. The DVWA screenshots above are evidence of the local lab tests; they are not screenshots of the Flask demo.

## Limitations

- The screenshots document the actions visible in the local lab. The current evidence set does not include a separate screenshot of the DVWA database reset completion page.
- The brute-force screenshot shows the tested sample run; it does not demonstrate 1,000 attempts per minute. The 1,000/minute section is a proposed defense design, not a measured load test.
- Production readiness would additionally require HTTPS, CSRF protections where applicable, secure session configuration, MFA, persistent/shared rate limiting, and monitoring.

## Conclusion

The local DVWA exercise demonstrated three common login-related weaknesses: missing brute-force protection, weak MD5 password storage, and SQL injection. The evidence is included above, along with risk ratings and practical remediation guidance.
