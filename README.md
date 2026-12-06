# Login Page Security Review — NV ProjectLab Cybersecurity Interview Task

## Project overview

This project documents a security review of a deliberately vulnerable DVWA instance running in a local Kali Linux lab. The practical work demonstrates three login-related weaknesses:

1. Missing brute-force protection
2. Weak password storage using unsalted MD5
3. SQL injection

The report includes the test environment, evidence screenshots, risk assessment, and recommended mitigations. All testing described here was performed against the local training environment.

## Test environment

| Item | Configuration |
|---|---|
| Application | Damn Vulnerable Web Application (DVWA) |
| Deployment | Docker on Kali Linux |
| Local URL | `http://127.0.0.1:8080` |
| DVWA security level | Low |
| Tools | Burp Suite Community Edition, MariaDB CLI, CrackStation, Firefox |
| Scope | Local lab only; no external production systems |

### Environment setup and proxy configuration

**1. DVWA container started**

![DVWA Docker run command](screenshots/01-dvwa-docker-run.png)

**2. Running containers verified**

![DVWA and Juice Shop containers running](screenshots/02-dvwa-containers-running.png)

**3. DVWA application opened**

![DVWA homepage](screenshots/03-dvwa-homepage.png)

**4. DVWA security level set to Low**

The screenshot also shows that PHPIDS was disabled during this test session.

![DVWA security level and PHPIDS status](screenshots/04-dvwa-security-low-phpids.png)

**5. Burp Suite proxy listener configured**

![Burp Suite proxy listener](screenshots/05-burp-proxy-listener.png)

**6. Firefox configured to use the Burp proxy**

![Firefox manual proxy settings](screenshots/06-firefox-proxy-settings.png)

## Findings

### 1. Missing brute-force protection

**Risk: High**

The DVWA Brute Force module was tested with Burp Suite Intruder against the local lab. The captured results show multiple password guesses receiving HTTP 200 responses. In the sample run, the response length for the `password` payload differs from the other attempts, which was used as an indicator during the exercise.

**Evidence**

**7. Login request captured in Burp Proxy**

![Burp intercepted login request](screenshots/07-burp-intercept-login-request.png)

**8. Intruder payload positions configured**

![Burp Intruder payload positions](screenshots/08-intruder-payload-positions.png)

**9. Intruder request configured**

![Burp Intruder request configuration](screenshots/09-intruder-request-configuration.png)

**10. Intruder results**

![Burp Intruder results](screenshots/10-intruder-results.png)

**Remediation**

- Apply rate limits per account and per IP address.
- Add progressive delays after repeated failed attempts.
- Use CAPTCHA when suspicious activity is detected.
- Enable multi-factor authentication (MFA).
- Monitor and alert on unusual failed-login patterns.
- Avoid permanent account lockouts that attackers could abuse for denial of service.

### 2. Weak password storage

**Risk: Critical**

The DVWA `users` table contains unsalted MD5 password hashes. The MariaDB output shows the usernames and stored hash values. The CrackStation result demonstrates that the hash `5f4dcc3b5aa765d61d8327deb882cf99` matches the password `password`.

**Evidence**

**11. MD5 hash recovered with CrackStation**

![CrackStation MD5 result](screenshots/11-crackstation-md5-result.png)

**14. Stored usernames and password hashes in MariaDB**

![MariaDB users table with password hashes](screenshots/14-mariadb-user-hashes.png)

**Remediation**

Never store plaintext passwords or use fast general-purpose hashes such as MD5 or SHA-1 for password storage. Use a dedicated password-hashing algorithm such as Argon2id, scrypt, or bcrypt, with a unique salt per password and appropriately tuned cost parameters.

### 3. SQL Injection

**Risk: Critical**

The DVWA SQL Injection module returned multiple records when a boolean-based test input was submitted. A UNION-based test displayed usernames and password hashes from the local training database. These results demonstrate that untrusted input was interpreted as part of an SQL query.

**Evidence**

**12. Boolean-based SQL Injection result**

![DVWA SQL Injection boolean-based result](screenshots/12-sqli-or-boolean-result.png)

**13. UNION-based SQL Injection result**

![DVWA SQL Injection UNION result](screenshots/13-sqli-union-result.png)

**Remediation**

- Use parameterized queries or prepared statements.
- Never concatenate user-controlled input into SQL query strings.
- Apply least-privilege permissions to database accounts.
- Avoid exposing detailed database errors to end users.

Example of a parameterized query:

```python
cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
```

## Risk assessment

| Finding | Risk | Reason |
|---|---|---|
| Missing brute-force protection | High | Repeated guesses were accepted without visible throttling or lockout in the observed sample. |
| Weak password storage (unsalted MD5) | Critical | A database disclosure can allow fast offline password recovery. |
| SQL Injection | Critical | Manipulated input exposed records and password hashes from the lab database. |

## Brute-force protection strategy: 1,000 attempts per minute

1,000 attempts per minute is approximately 16.7 requests per second. A suitable defense should combine per-account and per-IP limits, progressive backoff, temporary rather than permanent lockout, risk-based CAPTCHA, MFA, generic authentication errors, and centralized monitoring.

A shared rate-limit store such as Redis is needed for multi-worker deployments. Account-based controls matter because an attacker can rotate IP addresses; IP-only limits are not sufficient. The goal is to slow automated guessing while keeping normal sign-ins usable.

**Note:** The screenshots document the sample Intruder run. They do not demonstrate a measured load test of 1,000 attempts per minute. The 1,000/minute figure is a proposed defense-design scenario, not a measured result.

## Remediation and corrected version

The repository also contains separate `vulnerable/` and `fixed/` implementation folders for comparing an insecure login flow with a corrected approach. The corrected implementation should use parameterized SQL, a modern salted password hash such as scrypt, Argon2id, or bcrypt, and shared rate limiting in a production deployment.

The DVWA screenshots above are evidence from the local lab. They are not screenshots of the separate Flask demonstration.

## Limitations

- The available screenshot set contains 14 evidence images. There is no separate screenshot showing completion of the DVWA database reset page.
- The brute-force screenshot shows the sample run only; it does not establish a measured rate of 1,000 attempts per minute.
- The lab uses DVWA with its security level set to Low. Results should not be treated as a test of a production application.
- A production deployment would additionally require HTTPS, secure session configuration, CSRF protections where applicable, MFA, persistent/shared rate limiting, and monitoring.

## Conclusion

The local DVWA exercise demonstrated three common login-related security weaknesses: missing brute-force protection, weak MD5 password storage, and SQL injection. The 14 screenshots in the `screenshots/` directory are linked above in the relevant sections. Each image link uses the exact filename currently stored in the repository.

---

**Project:** NV ProjectLab Cybersecurity Interview Task  
**Environment:** Kali Linux, Docker, DVWA, Burp Suite Community Edition
