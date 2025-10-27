# Semgrep Rules Configuration

This directory contains Semgrep rules for detecting vulnerabilities in source code.

## Rule Structure

Rules are organized by vulnerability type:

### SQL Injection
- Pattern matching for SQL queries with user input
- Detects f-strings, format strings, and concatenation
- Language support: Python, JavaScript, Java

### XSS (Cross-Site Scripting)
- Pattern matching for DOM manipulation with user input
- Detects innerHTML, eval(), and document.write()
- Language support: JavaScript, TypeScript, Python

### CSRF (Cross-Site Request Forgery)
- Pattern matching for missing CSRF token validation
- Detects unsafe form submissions
- Language support: Python (Django, Flask), JavaScript

## Using Custom Rules

To add custom Semgrep rules:

1. Create YAML files in this directory
2. Reference them in the VulnerabilityDetector service
3. Run Semgrep with: `semgrep --config=<rule-file> <target>`

## Standard Semgrep Rulesets

The application uses these public rulesets:

- `p/owasp-top-ten`
- `p/security-audit`
- `p/cwe-top-25`

To update: `semgrep --update`
