# WAF Comparison: Cloudflare vs. AWS vs. Azure vs. F5

```text
# --------------------------------------------------------------------------
# NOTES:    CompetitiveAnalysis.md
# --------------------------------------------------------------------------
# ABSTRACT: Budgetary and operational comparison of WAF options, including
#     F5 BIG-IP and the open-source SwagWAF evaluation layer.
# CREATED:  261215 BY: Joe Negron - LogicWizards
# UPDATED:  261215 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.1
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: Joe Negron - LogicWizards
# TECHLEAD: Joe Negron - LogicWizards
# --------------------------------------------------------------------------
```

To choose between **Cloudflare WAF, AWS WAF, Azure WAF, and F5 WAF**, align the
selection with your infrastructure footprint, capabilities, operating model,
and total cost. Cloudflare offers edge services with published plans; AWS and
Azure offer cloud-native options; and F5 provides granular control across
supported deployment models. **F5 BIG-IP Virtual Edition (VE) can be the
stronger fit for an enterprise that already has F5 expertise, infrastructure,
and vendor support**, especially when application delivery and security can
share the same platform. This is a workload-specific recommendation, not a
claim that F5 is always cheaper or that the products are interchangeable.

**SwagWAF is in a separate class:** free and open-source software that runs on
BIG-IP LTM, not a commercial WAF service or a replacement for one. It can
provide an initial protection and visibility layer and help teams collect
evidence for evaluating a higher-priced option.

---

### Relative Budgetary Comparison (S / M / L Web Apps)

Pricing models vary drastically across these vendors—from domain subscriptions
to metered request inspection and gateway capacity.[^1] **The scenarios below
are sizing inputs, not verified quotes or equivalent feature bundles.** Obtain
current, region- and contract-specific prices for the same coverage, HA,
support, and traffic before making a budget decision. The originating AI
draft's dollar estimates were not supported by itemized quotes.

**Assumptions for Monthly Estimates:**
* **Small (S):** ~5M requests/mo, 1 domain/app, standard OWASP rules, basic bot protection.
* **Medium (M):** ~100M requests/mo, 2–3 domains/apps, managed rulesets + active bot/rate-limiting rules.
* **Large (L):** ~1B+ requests/mo, 10+ domains/apps, advanced bot defense, API security, and DDoS mitigation.

| Vendor & primary model | Pricing mechanics | Small scenario | Medium scenario | Large scenario |
| :--- | :--- | :--- | :--- | :--- |
| **[Cloudflare WAF][cf-pricing]** | Published domain plans: Free $0, Pro $20–$25/month, Business $200–$250/month; contract pricing and add-ons vary.[^2] | Select a plan with the required features; price and suitability depend on the workload. | Price the required zones, features, and add-ons. | Obtain a contract quote for the required protections and support. |
| **[AWS WAF][aws-pricing]** | Metered WAF, rule and request charges under the applicable pricing period; premium protections and supporting services can add cost.[^3] | Calculate with the actual rules and resources. | Include request volume, premium rules, logging, and infrastructure. | Model attack traffic, protection tiers, and multi-account operations. |
| **[Azure WAF][azure-pricing]** | Pricing depends on the selected Application Gateway or Front Door deployment, capacity, and related services.[^4] | Calculate the selected SKU and capacity. | Include traffic, capacity, and managed services. | Quote multi-region capacity, support, and related services. |
| **[F5 WAF][f5-pricing]** | BIG-IP VE, appliances, and Distributed Cloud have distinct licensing, infrastructure, and support models.[^5] | Compare incremental licensed capacity on existing BIG-IP with a new VE or appliance. | Include HA, required modules, operations, and any existing entitlements. | Quote capacity, redundancy, modules, support, and multi-site requirements. |
| **[SwagWAF](../README.md)** *(separate class)* | GPLv3-licensed software: **$0 SwagWAF license fee**. BIG-IP LTM/VE, infrastructure, support, engineering, logging, and operations are not free by implication. | Evaluate on existing licensed capacity where appropriate. | Size traffic, logging, and operations; validate isolation and HA. | Assess scalability, staffing, resilience, and commercial WAF gaps. |

For an existing F5 estate, compare both **incremental spend** and fully
allocated total cost of ownership (TCO): available capacity and entitlements,
additional WAF/module licensing, VE compute, support, automation, security
operations, and redundancy. Existing investment may improve F5 economics, but
does not make the underlying platform or licensed features free.

---

### Feature Comparison Matrix

| Feature / Capability | Cloudflare WAF | AWS WAF | Azure WAF | F5 WAF (Distributed Cloud / BIG-IP) |
| :--- | :--- | :--- | :--- | :--- |
| **Deployment Architecture** | Global Edge SaaS (Reverse Proxy) | Cloud-Native (CloudFront, ALB, API GW) | Cloud-Native (Front Door, App Gateway) | Hybrid: Global Edge SaaS, Cloud VM, or On-Prem Hardware |
| **Setup & Management** | DNS/proxy onboarding and portal; complexity varies | IAM and infrastructure-as-code integration | Azure Portal and infrastructure-as-code integration | Existing F5 specialists can reuse BIG-IP expertise and automation; new teams need training and tuning |
| **DDoS Protection** | Unmetered DDoS protection listed on domain plans; coverage depends on the service | Shield Standard and Advanced offer different protection and pricing.[^6] | Protection and pricing depend on service and tier.[^7] | Capabilities depend on Distributed Cloud or licensed BIG-IP modules |
| **Bot Management** | Plan-dependent bot mitigation | Managed and premium bot protections; pricing depends on the applicable period | Bot protection varies by ruleset and deployment | Behavioral defenses vary by product and license |
| **API Security & Discovery** | Schema validation and discovery vary by plan | Managed and premium rule groups; verify current pricing | Inspection and API Management integration vary by deployment | API protection and discovery vary by product and license |
| **False Positive Tuning** | Rule overrides and plan-dependent scoring | Rule exclusions and WAF capacity management[^8] | Per-rule exclusions and custom priority rules | Policy and signature tuning; learning capabilities vary by product |
| **Zero-Day / Virtual Patching** | Managed rules and edge updates | AWS Managed Rules updates | Microsoft-managed rules and threat intelligence | Managed signatures and policy tuning; verify product coverage |

Capabilities, licenses, and support vary by product, tier, and configuration;
validate the selected SKUs rather than assuming parity within a vendor.

### SwagWAF: a separate open-source evaluation layer

| Area | SwagWAF |
| :--- | :--- |
| **Cost and platform** | Free, [GPLv3-licensed](../LICENSE) iRule on an appropriately licensed BIG-IP LTM/VE; the F5 platform and operations have their own costs. |
| **Protection** | Configurable request-rate controls, literal-pattern payload inspection, TLS and HTTP hardening. Coverage is narrower than a managed enterprise WAF and is not semantic AI guardrails. |
| **Evidence for investment** | Correlate request, rate-limit, and payload events in the organization's SIEM; measure traffic, apparent attack patterns, false positives, and operational effort to inform a commercial WAF evaluation. Logs alone do not prove complete coverage or ROI. |
| **Operations and support** | Teams own policy, validation, and support for SwagWAF; F5 platform support does not imply vendor support for the custom rule. Validate on the target version before deployment. |
| **NGINX future** | An NGINX Open Source edition is envisioned, with feature parity as a goal. It is not available or validated as equivalent, and no release date is committed. |

SwagWAF v0.4.1 remains a development candidate; device validation and
acceptance gates are incomplete. See the [device-test handoff](testing-v04-device.md).

---

### SWOT Analysis by Vendor

#### 1. Cloudflare WAF
* **Strengths:** Published domain plans; global Anycast edge network; potentially fast time-to-value.
* **Weaknesses:** Advanced bot and API features can require higher tiers or add-ons; per-domain pricing multiplies costs when managing many domains.
* **Opportunities:** Consolidating CDN, DNS, Zero Trust, and WAF into a single vendor to reduce multi-tool cloud bills.
* **Threats:** Strict compliance environments that prohibit routing traffic through a third-party external proxy outside their primary cloud VPC.

#### 2. AWS WAF
* **Strengths:** Native integration with CloudFront, ALB, API Gateway, and Cognito; pure pay-as-you-go model with no high upfront entry cost; easily automated via Infrastructure-as-Code.
* **Weaknesses:** Request-based and premium-rule billing can vary during traffic spikes; Shield Advanced terms, rule limits, and Web ACL Capacity Units (WCUs) require careful review.
* **Opportunities:** Using CloudFront flat-rate bundles or scoping down rules to block bad traffic early before it triggers expensive premium bot inspection.
* **Threats:** High operational overhead when managing rules across multi-account or multi-cloud architectures.

#### 3. Azure WAF
* **Strengths:** Integration with Azure Application Gateway (regional) and Azure Front Door (global); Microsoft Threat Intelligence; consolidated billing for Microsoft-centric enterprises.
* **Weaknesses:** Gateway and capacity costs can be significant for small workloads; compare rules, propagation, and bot features against current requirements.
* **Opportunities:** Leveraging Front Door Premium to bundle global CDN, Private Link origin security, and WAF into one predictable SKU.
* **Threats:** Multi-cloud deployments may require additional routing, integration, or management outside Azure-native tooling.

#### 4. F5 WAF (Distributed Cloud & BIG-IP)
* **Strengths:** Deep L7 controls and flexible policy; BIG-IP VE can extend familiar F5 operations into supported virtual environments. Existing expertise, vendor support, and licensed infrastructure can improve the business case.
* **Weaknesses:** Licensing, capacity, and support must be priced for the selected deployment; policy tuning requires expertise, and BIG-IP and Distributed Cloud are not identical products.
* **Opportunities:** Combine application security with BIG-IP LTM and DNS for traffic management and resilience across legacy and modern applications; reuse validated automation and existing operational skills.
* **Threats:** Cloud-native teams preferring lightweight, developer-friendly edge WAFs over heavy security appliances.

#### 5. SwagWAF (separate open-source class)
* **Strengths:** Free and open source; reuses existing BIG-IP LTM and provides actionable security events for an initial, low-incremental-license-cost evaluation.
* **Weaknesses:** Requires BIG-IP and engineering ownership; limited detection scope and no claim of commercial WAF feature parity or managed support.
* **Opportunities:** Use measured traffic, event trends, false positives, and operating costs to guide investment; an NGINX edition with parity as a goal is planned.
* **Threats:** Treating a custom iRule or its logs as a substitute for a full WAF, DDoS service, semantic guardrail, or production validation.

### F5 operating model: delivery, security, and visibility

For an enterprise already operating F5, BIG-IP VE can combine licensed WAF
capabilities with LTM and BIG-IP DNS. With correctly designed, configured,
licensed, and tested HA, health monitoring, and DNS behavior, these components
can support automated local and cross-site failover; no configuration guarantees
hands-free recovery in every failure scenario.[^5]

Existing F5 subject-matter experts (SMEs) can manage the platform and approved
policies, while application owners can participate through a governed
self-service workflow with appropriate access, approvals, and audit. A FOSS
F5 toolkit can be evaluated to reuse automation; confirm its availability,
license, feature maturity, and suitability for the environment. These
self-service and toolkit capabilities are an integration direction, not a
claim that SwagWAF already delivers them.

Forward F5 and SwagWAF syslog events to the organization's chosen security
information and event management (SIEM) platform or syslog aggregator for a
potential **single pane of glass** for security teams. This requires configured
collection, parsing, access, dashboards, and verified event receipt; syslog
emission alone does not establish an integrated dashboard or alerting.

---

### Summary Recommendation
* **Choose Cloudflare** if you want predictable monthly costs, built-in CDN/DDoS protection, and fast setup without managing infrastructure.
* **Choose AWS or Azure WAF** if your apps are strictly single-cloud, compliance requires keeping traffic inside your cloud provider's backbone, and you want native IaC deployment.
* **Favor F5 BIG-IP/VE for evaluation** when an enterprise already has F5
  infrastructure, in-house expertise, and support, and values bringing WAF,
  LTM, DNS, and operations together. Compare incremental and full lifecycle
  costs against the alternatives and verify the required licensed features.
* **Consider SwagWAF alongside the comparison** when an existing BIG-IP team
  wants a free, open-source starting point for limited controls and security
  metrics before deciding whether to explore a commercial WAF. It is
  complementary, not equivalent; an NGINX port is a future goal.

---

### References & Footnotes

[^1]: Include load balancing, egress, logging, support, HA, and personnel in comparable quotes. The scenarios do not establish feature or service parity.
[^2]: [Cloudflare Network & CDN pricing](https://www.cloudflare.com/plans/network-cdn/); plan prices depend on billing period and add-ons.
[^3]: [AWS WAF pricing](https://aws.amazon.com/waf/pricing/). AWS states that a new protected-resource and request pricing model starts **February 1, 2027**; usage through January 31, 2027 uses the preceding model. Apply the correct date and agreement.
[^4]: [Azure WAF pricing](https://azure.microsoft.com/en-us/pricing/details/web-application-firewall/); region, selected service, capacity, and agreement affect pricing.
[^5]: [F5 BIG-IP Virtual Edition](https://www.f5.com/products/big-ip-services/virtual-editions); product and licensing availability must be confirmed for the selected environment.
[^6]: [AWS Shield pricing](https://aws.amazon.com/shield/pricing/); confirm current entitlements and conditions.
[^7]: [Azure DDoS Protection pricing](https://azure.microsoft.com/en-us/pricing/details/ddos-protection/); confirm selected tier and region.
[^8]: [AWS WAF pricing](https://aws.amazon.com/waf/pricing/); capacity charges and limits depend on the applicable pricing period and agreement.

[cf-pricing]: https://www.cloudflare.com/plans/network-cdn/
[aws-pricing]: https://aws.amazon.com/waf/pricing/
[azure-pricing]: https://azure.microsoft.com/en-us/pricing/details/web-application-firewall/
[f5-pricing]: https://www.f5.com/products/big-ip-services/virtual-editions
