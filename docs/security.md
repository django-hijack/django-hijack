# Security Policy

## Preamble

Security is a vital part of any software that deal with authentication. Security will be
our first and last thought when considering contributions. We tried to keep this package
as small as possible to allow users as well as developers to comprehend security
implications.

## Security contact information

Please do not use GitHub's issue tracker for vulnerability reports. To report a security
vulnerability, use one of these contacts:

- Send an email to [security@codingjoe.dev](mailto:security@codingjoe.dev?subject=security+disclosure) (preferably encrypted).
  ```
  -----BEGIN PGP PUBLIC KEY BLOCK-----

  xjMEaXUi2xYJKwYBBAHaRw8BAQdALsSpTW3Ca2y8DBQQZnDfkM9MqHsSW44c
  tcNjtGrpn/TNLWpvaGFubmVzQG1hcm9uLmZhbWlseSA8am9oYW5uZXNAbWFy
  b24uZmFtaWx5PsLAEQQTFgoAgwWCaXUi2wMLCQcJEGi4fWFj6qTNRRQAAAAA
  ABwAIHNhbHRAbm90YXRpb25zLm9wZW5wZ3Bqcy5vcmfnFZ7S1vJS2auBXGJw
  aff75bbZy374HYQ4HrkAzYfQXgMVCggEFgACAQIZAQKbAwIeARYhBC+cU6JZ
  45GiQmkihGi4fWFj6qTNAADl2AD8DUHprINBF6J+JYE56nfifRoM7vwYAXkg
  dNppJpYoWVsA/RkklQ/hoYgFa+0zui/KuOdFgnE+NF9uqhpKXLapVHQOzjgE
  aXUi2xIKKwYBBAGXVQEFAQEHQD8hgxKDTY6Sac1e5nERNddJaeAqDBaEElgO
  Mh+bfutWAwEIB8K+BBgWCgBwBYJpdSLbCRBouH1hY+qkzUUUAAAAAAAcACBz
  YWx0QG5vdGF0aW9ucy5vcGVucGdwanMub3JnIEreyydzaw0CJssrd7C7gLJS
  aYDOR2vyd9mvY6FYCtwCmwwWIQQvnFOiWeORokJpIoRouH1hY+qkzQAAE0UB
  AJmZoBneKX0vEr8TMNtx3VVTmwr+0xA2odcGXDatndZEAP9dfGZCxY0rgvVF
  gtjn/I1sflR0qlrRPZH/a+hJGGiiAw==
  =7iiC
  -----END PGP PUBLIC KEY BLOCK-----
  ```
- Contact me via [Signal](https://signal.me/#eu/Jjz57AkYRM1n1BRSH4jqMSIgSJS3Cy7kkINAXCbB2GX-EjfW_x9Iz4_bo4ivaxc5).

## Disclosure

A community of volunteers maintains this open-source software. Before you make a public disclosure, allow up to 90 days for a response. If you receive no response after 90 days, you can disclose the vulnerability publicly.

## Safe Harbor Commitment

The maintainers and contributors will not pursue legal action against researchers who act in good faith and obey this Policy. We prohibit unauthorized access to personal data, intellectual property theft, and malicious exploitation.

This safe harbor does not cover unsupervised AI use. We prohibit automated AI scans, probes, and exploitation attempts.

## Bug Bounty & Attribution

We do not offer a bug bounty program. We appreciate security researchers who responsibly disclose vulnerabilities to us.

If you want us to acknowledge your contribution, tell us when you report the vulnerability. We will include your name in our list of security researchers unless you prefer to remain anonymous.

## Generative AI

Do not use generative AI to write your report. We want your own analysis in your own words. You can use AI to examine a finding or build a proof of concept. You must examine all AI-assisted work yourself before you submit it.

We do not credit vulnerabilities that AI or automated tools find. We credit human effort.

## Security Updates

We give security vulnerabilities priority. Once we confirm a vulnerability, we release a fix as soon as possible. We share security updates through our usual channels, including release notes and announcements on our project page.

## Supported Versions

We support dependencies in their upstream mainline support windows. We do not support versions in the extended security support window. This applies mainly to Python, Node, and Django.

We run tests of new feature releases on mainline versions. We backport security fixes to all release lines with dependencies in the extended security window. As a result, users on older release lines can still receive security fixes.

We ship changes to supported dependency versions in a minor release. Patch releases keep the same dependency support range. They can contain bug fixes and security patches.

If a dependency has no release or maintenance schedule, we support the latest major release. When we deprecate a dependency version, we ship a minor release.

The package metadata always includes the dependency constraints, so package managers can resolve a compatible version.

## Security concepts for known risks

### Cross-Site-Request-Forging (CSRF)

We use the [csrf_protect] decorator to enforce Django's CSRF protection
on all or views. This is also why we only support `POST` requests.

### Session injection / poisoning

Django's session engines, especially the `signed_cookies` engine, try to prevent session
injection as much as possible. However, you should make sure, that you do not use
user input as a session key anywhere in your application. An attacker could use this
as an attack vector.

### Misconfiguration

Configuration options are kept to a minimum. We prefer user extending behavior by the
means of inheritance to ensure a better understanding of the behavior.

Custom permission check method (`PERMISSION_CHECK`) require keyword arguments only
to avoid argument mismatching.

### Permission escalation

**Writing custom permission check functions is highly dangerous.**
If you create your own permission check, make sure to test your implementation against
all possible scenarios to prevent permission escalation.

### Undeliberate action

The built-in hijack notification can only be permanently hidden by setting the
`HIJACK_INSERT_BEFORE` setting to `None`.
To protect users from performing operations as another user without their
knowledge, it should only be set to `None` if an equivalent global notification has been
built into your project - for example, in a project-wide layout file.

### Session expiration extension

Hijack does not extend a users original session life. If the original user is due
for reauthentication, the session will expire as it used to.

### Session leaking

Hijack uses Django's `login` utility function, that flushes the session every time
a users is being hijacked or released ensure that no session data leaks from one user
to another. The only exception is the session expiry which is transferred from one
session to another.

[csrf_protect]: https://docs.djangoproject.com/en/stable/ref/csrf/#django.views.decorators.csrf.csrf_protect
