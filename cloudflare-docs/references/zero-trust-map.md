# Zero Trust (Cloudflare One): where the docs are

Cloudflare's docs call the product "Cloudflare One"; the dashboard menu calls it "Zero Trust". Access (sign-in in front of a site) is one part of it. Every page is under the product `cloudflare-one`, and the script also accepts `zero-trust` and `access` as names for it.

All paths are on `https://developers.cloudflare.com`; read any of them with `cfdocs.py page <path>`. Checked against the live indexes on 2026-12-21. If a path returns 404, find the page again with `cfdocs.py search <title words> --in zero-trust`.

## Contents

1. Searching
2. Sections
3. First setup
4. Protecting a site with Access
5. Policies
6. How people sign in
7. Scripts and machines
8. Users, seats, plans and limits
9. Tunnel, Gateway and devices
10. Logs and troubleshooting
11. API and command line
12. Points that are easy to get wrong

## 1. Searching

    cfdocs.py search one-time pin --in zero-trust        titles, addresses and summaries of every page
    cfdocs.py index cloudflare-one/access-controls       one section (any section of the table below)

`search` does not read page text. If it finds nothing, open the likely page and use `--grep`. For example, "team domain" is explained in `/cloudflare-one/faq/getting-started-faq/`.

## 2. Sections

| Section | `index` name |
|---|---|
| Access: applications, policies, service tokens | `cloudflare-one/access-controls` |
| Identity providers and other integrations | `cloudflare-one/integrations` |
| Tunnel and private networks | `cloudflare-one/networks` |
| Gateway: DNS, network and HTTP filtering | `cloudflare-one/traffic-controls` |
| Device client (formerly WARP) | `cloudflare-one/team-and-resources/devices/cloudflare-one-client` |
| Logs and analytics | `cloudflare-one/insights` |
| Data loss prevention | `cloudflare-one/data-loss-prevention` |
| Browser isolation | `cloudflare-one/remote-browser-isolation` |
| Email security | `cloudflare-one/email-security` |

## 3. First setup

| Page | Path |
|---|---|
| Get started: team name, plan, payment details | `/cloudflare-one/setup/` |
| FAQ: team name and team domain | `/cloudflare-one/faq/getting-started-faq/` |
| Roles and permissions of dashboard members | `/cloudflare-one/roles-permissions/` |

## 4. Protecting a site with Access

| Page | Path |
|---|---|
| Choose an application type | `/cloudflare-one/access-controls/applications/choose-application-type/` |
| Self-hosted application (dashboard steps, public path overrides) | `/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/` |
| Access for Workers (`workers.dev`, one Worker, all Workers; which rule wins) | `/workers/configuration/cloudflare-access/` |
| Application paths and wildcards | `/cloudflare-one/access-controls/policies/app-paths/` |
| Authorization cookie | `/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/` |
| Validate JWTs, and where to copy the AUD tag | `/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/validating-json/` |
| Application token (claims) | `/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/application-token/` |
| Session length | `/cloudflare-one/access-controls/access-settings/session-management/` |
| Login page and block page | `/cloudflare-one/reusable-components/custom-pages/access-login-page/`, `/cloudflare-one/reusable-components/custom-pages/access-block-page/` |

## 5. Policies

| Page | Path |
|---|---|
| Policies: Allow, Block, Bypass, Service Auth; Include, Require, Exclude | `/cloudflare-one/access-controls/policies/` |
| Create and reuse a policy | `/cloudflare-one/access-controls/policies/policy-management/` |
| Common policies (examples) | `/cloudflare-one/access-controls/policies/common-policies/` |
| Rule groups | `/cloudflare-one/access-controls/policies/groups/` |
| Require MFA | `/cloudflare-one/access-controls/policies/mfa-requirements/` |

## 6. How people sign in

| Page | Path |
|---|---|
| Identity providers (overview) | `/cloudflare-one/integrations/identity-providers/` |
| One-time PIN (a code by email) | `/cloudflare-one/integrations/identity-providers/one-time-pin/` |
| Cloudflare account as sign-in (the default) | `/cloudflare-one/integrations/identity-providers/cloudflare/` |
| Google, GitHub, Microsoft Entra ID | `/cloudflare-one/integrations/identity-providers/google/`, `/cloudflare-one/integrations/identity-providers/github/`, `/cloudflare-one/integrations/identity-providers/entra-id/` |
| University or company sign-in: generic SAML, generic OIDC | `/cloudflare-one/integrations/identity-providers/generic-saml/`, `/cloudflare-one/integrations/identity-providers/generic-oidc/` |

## 7. Scripts and machines

| Page | Path |
|---|---|
| Service tokens (a program passes Access without a browser) | `/cloudflare-one/access-controls/service-credentials/service-tokens/` |
| Mutual TLS | `/cloudflare-one/access-controls/service-credentials/mutual-tls-authentication/` |

## 8. Users, seats, plans and limits

| Page | Path |
|---|---|
| Seat management (who counts as a user) | `/cloudflare-one/team-and-resources/users/seat-management/` |
| Account limits | `/cloudflare-one/account-limits/` |
| Spending limits, budget alerts, products billed by usage | `/billing/manage/spend-management/`, `/billing/manage/budget-alerts/`, `/billing/understand/usage-based-billing/` |
| Prices (not in the docs; open in a browser) | `https://www.cloudflare.com/plans/zero-trust-services/` |

## 9. Tunnel, Gateway and devices

| Page | Path |
|---|---|
| Cloudflare Tunnel | `/cloudflare-one/networks/connectors/cloudflare-tunnel/` |
| Create a tunnel in the dashboard | `/cloudflare-one/networks/connectors/cloudflare-tunnel/get-started/create-remote-tunnel/` |
| DNS filtering, first steps | `/cloudflare-one/traffic-controls/get-started/dns/` |

## 10. Logs and troubleshooting

| Page | Path |
|---|---|
| Who signed in (Access authentication logs) | `/cloudflare-one/insights/logs/dashboard-logs/access-authentication-logs/` |
| Troubleshoot Access | `/cloudflare-one/access-controls/troubleshooting/`, `/cloudflare-one/troubleshooting/access/` |
| Identity FAQ | `/cloudflare-one/faq/authentication-faq/` |
| What changed in Access | `/cloudflare-one/changelog/access/` |

## 11. API and command line

| Page | Path |
|---|---|
| API and Terraform | `/cloudflare-one/api-terraform/` |
| Access with the Cloudflare CLI (`cf`) | `/cloudflare-one/access-controls/cli-commands/` |
| REST API | `cfdocs.py api access applications`, `cfdocs.py api access policies`; for Gateway start with the product (`cfdocs.py api zero trust gateway rules`), because "gateway" alone finds AI Gateway |

## 12. Points that are easy to get wrong

These came up in real use. Confirm them on the page named before relying on them.

- **Two separate plans.** Workers and Zero Trust are billed separately, and each has a free plan. Paying for one does not pay for the other.
- **Setup comes first.** Access needs a Zero Trust organization: a team name and a plan. Payment details are asked for even on the free plan (`/cloudflare-one/setup/`).
- **`workers.dev` works.** The self-hosted application page says the domain must be an active zone of the account. The Access for Workers page says a `workers.dev` hostname can be protected with a self-hosted application too.
- **One-time PIN is not automatic.** New organizations start with the Cloudflare account sign-in; add the PIN under Integrations > Identity providers.
- **Bypass removes the sign-in and is not logged.** On an application without a path it opens the whole site. For one public path, a public path override on the same application does the job without a second application.
- **The most specific rule wins.** Hostname or path first, then the Worker, then the whole account.
- **Menu names move.** Quote the menu path from the current page. If the user sees something else, ask for a screenshot instead of guessing.
