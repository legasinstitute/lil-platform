# ADR 0003: authentik as the single identity provider

Date: 2026-12-17. Status: accepted (Console and Access Architecture v1.0, approved by the CEO).

Decision: every person signs in through authentik. Staff and admins use biometric passkeys; only the CEO and second admin create, change or remove non-learner accounts; invitations replace passwords sent by email.

Why: one sign-in, one MFA and one switch to remove all access; OIDC, SAML, SCIM and passkeys supported; MIT licence.

Consequences: Moodle, the Console, the community and every later tool must support OIDC or SAML through authentik.
