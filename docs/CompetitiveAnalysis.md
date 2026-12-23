# WAF Comparison: Cloudflare vs. AWS vs. Azure vs. F5

```
# --------------------------------------------------------------------------
# NOTES:    docs/CompetitiveAnalysis.md
# --------------------------------------------------------------------------
# ABSTRACT: Budgetary and operational comparison of WAF options, including
#     F5 BIG-IP and the open-source SwagWAF evaluation layer.
# CREATED:  261211 BY: Joe Negron - LogicWizards
# UPDATED:  261215 BY: Joe Negron - LogicWizards
# UPDATED:  261216 BY: Joe Negron - LogicWizards
# VERSION:  0.4.0.2
# TARGET:   SwagWAF v0.4.1 (draft)
# ARCHITECT: Joe Negron - LogicWizards
# TECHLEAD: Joe Negron - LogicWizards
# --------------------------------------------------------------------------
```

To choose between **Cloudflare, AWS, Azure, and F5 WAF Platforms**, the most prudent approach is to align the selection with your infrastructure footprint, internal capabilities, operating model, corporate culture and factor all of those int total cost of ownership or TCO.

- Cloudflare offers edge services with published plans;
- AWS and Azure offer cloud-native options, but the hidden costs will add up - with additional consumption costs hidden behind OpEx line-items can cryptic SKUs;
- F5 provides granular control across supported deployment models.

>**F5 BIG-IP Virtual Edition (VE) can be the stronger fit for an enterprise that already has F5 expertise, virtualization infrastructure, and vendor support**. This is especially true when application delivery and security can share the same platform. This is a workload-specific observation, neither a claim that F5 is always less expensive, nor that the products are interchangeable.

**SwagWAF is in a separate class:** free and open-source software that runs on BIG-IP LTM, not a commercial WAF service or a replacement for one. It can provide an initial protection and visibility layer and help teams collect the evidence they need for evaluating the need to investigate higher-priced options.

### Executive perspective: reuse skills, then invest where evidence warrants

The decision is not simply a choice between a “FREE iRule or Commercial WAF.” Any organization with BIG-IP expertise can evaluate SwagWAF on existing capacity, measure where its limited controls help, and use the evidence to decide whether to extend BIG-IP VE, add licensed F5 security, adopt F5 Distributed Cloud (XC), and/or augment the origin with Cloudflare or a cloud-native service. An edge service and BIG-IP can also coexist: edge DDoS mitigation and local application-delivery controls address different parts of the path.

The strategic hypothesis is that fewer independently operated platforms, reusable automation, and consistent evidence may reduce duplicated skills, incident-response efforts, and platform-specific “snowflakes.” That could return solutions architects the requisite time to focus on modernization and continuous improvement efforts. There is no guarantee with the increasing threat landscapes and AI-assisted attacks: a shared vendor does not eliminate the myriad complexities of hybrid-cloud networking, product-specific training, support, or testing. BIG-IP VE can reuse some existing BIG-IP configurations after compatibility validation; F5-XC provides a distinct SaaS control plane with its own APIs and operating model capable of extending nodes wherever your workloads exist.

SwagWAF is merely one component of an ecosystem, comprised of an expansive array of additional toolkits and dashboards available through (and maintained by) the f5-DevCentral community. Existing F5 automation and read-only portal tools can facilitate investigation; governed SwagWAF administration, EZ-VIP portal integration, and other cross-tool workflows remain separate modules extending other FOSS tools like BigIP-Reports for quick drilldowns into F5-AST to provide graphana visualizations, open-telemetry tools and Prometheus. An NGINX edition is a future goal for integration, not yet shipped with feature parity parity or a unified F5/NGINX management plane - just another module to provide deeper visibility into the components that enterprises rely on for site reliability engineering and automated HA fail-overs between clusters, data centers or other clouds within a distributed mesh.

**Measure before claiming savings:** establish a baseline and compare equivalent application coverage, traffic, availability and support. Track license and infrastructure costs; hours spent on onboarding, policy tuning and incident response; false positives and unresolved coverage gaps; and time available for planned improvements. Compare actual outcomes and staff capacity over a defined period; do not infer savings or avoided hires from tool count alone.

---

### Relative Budgetary Comparison (S / M / L Web Apps)

Pricing models vary drastically across these vendors—from domain subscriptions to metered request inspection and gateway capacity.[^1] **The scenarios below are sizing inputs, not verified quotes or equivalent feature bundles.** Obtain current, region- and contract-specific prices for the same coverage, HA, support, and traffic before making a budget decision. The originating AI draft's dollar estimates were not supported by itemized quotes.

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

For an existing F5 estate, compare both **incremental spend** and fully allocated total cost of ownership (TCO): available capacity and entitlements, additional WAF/module licensing, VE compute, support, automation, security operations, and redundancy. Existing investment may improve F5 economics, but does not make the underlying platform or licensed features free.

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

Capabilities, licenses, and support vary by product, tier, and configuration; validate the selected SKUs rather than assuming parity within a vendor.

### SwagWAF: a separate open-source evaluation layer

| Area | SwagWAF |
| :--- | :--- |
| **Cost and platform** | Free, [GPLv3-licensed](../LICENSE) iRule on an appropriately licensed BIG-IP LTM/VE; the F5 platform and operations have their own costs. |
| **Protection** | Configurable request-rate controls, literal-pattern payload inspection, TLS and HTTP hardening. Coverage is narrower than a managed enterprise WAF and is not semantic AI guardrails. |
| **Evidence for investment** | Correlate request, rate-limit, and payload events in the organization's SIEM; measure traffic, apparent attack patterns, false positives, and operational effort to inform a commercial WAF evaluation. Logs alone do not prove complete coverage or ROI. |
| **Operations and support** | Teams own policy, validation, and support for SwagWAF; F5 platform support does not imply vendor support for the custom rule. Validate on the target version before deployment. |
| **NGINX future** | An NGINX Open Source edition is envisioned, with feature parity as a goal. It is not available or validated as equivalent, and no release date is committed. |

SwagWAF v0.4.1 remains a development candidate; device validation and acceptance gates are incomplete. See the [device-test handoff](testing-v04-device.md).

---

### SWOT Analysis by Vendor

#### 1. Cloudflare WAF
* **Strengths:** Published domain plans; global Anycast edge network; potentially fast time-to-value.
* **Weaknesses:** Advanced bot and API features can require higher tiers or add-ons; per-domain pricing multiplies costs when managing many domains.
* **Opportunities:** Consolidating CDN, DNS, Zero Trust, and WAF into a single vendor to reduce multi-tool cloud bills.
* **Threats:** Strict compliance environments that prohibit routing traffic through a third-party external proxy outside their primary cloud VPC.

#### 2. AWS WAF
* **Strengths:** Native integration with CloudFront, ALB, API Gateway, and Cognito; pay-as-you-go and eligible CloudFront flat-rate options; infrastructure-as-code automation.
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

For an enterprise already operating F5, BIG-IP VE can combine licensed WAF capabilities with LTM and BIG-IP DNS. With correctly designed, configured, licensed, and tested HA, health monitoring, and DNS behavior, these components can support automated local and cross-site failover; no configuration guarantees hands-free recovery in every failure scenario.[^5]

Existing F5 subject-matter experts (SMEs) can manage the platform and approved policies, while application owners can participate through a governed self-service workflow with appropriate access, approvals, and audit. A FOSS F5 toolkit can be evaluated to reuse automation; confirm its availability, license, feature maturity, and suitability for the environment. These self-service and toolkit capabilities are an integration direction, not a claim that SwagWAF already delivers them.

Forward F5 and SwagWAF syslog events to the organization's chosen security information and event management (SIEM) platform or syslog aggregator for a potential **single pane of glass** for security teams. This requires configured collection, parsing, access, dashboards, and verified event receipt; syslog emission alone does not establish an integrated dashboard or alerting.

---

### Summary Recommendation
* **Evaluate Cloudflare** for edge CDN, DDoS mitigation and WAF, including alongside BIG-IP where defense in depth and origin protection justify it. Compare the contracted features, origin requirements and total costs.
* **Evaluate AWS or Azure WAF** for native integration and infrastructure as code. CloudFront and Front Door can also front external origins; assess routing, compliance, operations and the relevant service plan.
* **Favor F5 BIG-IP/VE for evaluation** when an enterprise already has F5 infrastructure, in-house expertise, and support, and values bringing WAF, LTM, DNS, and operations together. Compare incremental and full lifecycle costs against the alternatives and verify the required licensed features.
* **Consider SwagWAF alongside the comparison** when an existing BIG-IP team wants a free, open-source starting point for limited controls and security metrics before deciding whether to explore a commercial WAF. It is complementary, not equivalent; an NGINX port is a future goal. Validate version-specific behavior and acceptance before any production rollout.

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


---
## Budgetary Costs - OpEx vs CapEx

## Appendix: Enterprise Pricing Models, Consumption Costs & CapEx vs. OpEx

Compare fixed commitments, consumption, infrastructure, personnel and risk using actual proposals. Capital versus operating expense treatment depends on the contract and applicable accounting rules; finance should make that determination. The models below are planning prompts, not quotes.

---

### A1. Cloudflare: edge plans and contract options

Cloudflare publishes per-domain plans with unmetered DDoS protection, CDN and differing WAF and bot features; contract plans and add-ons vary.[^2] Review the actual order form for domains, traffic, support, service limits, overages, logging and optional services such as Workers or Argo. Unmetered edge mitigation does not make downstream origin, logging or all other costs zero. Check origin access and the identity-header trust boundary.

---

### A2. AWS WAF: pay as you go or CloudFront plans

Through **January 31, 2027**, pay-as-you-go pricing includes web access control list (ACL), rule and request charges, with additional capacity, inspection and premium-feature meters. Targeted Bot Control and Account Takeover Prevention have different rates; do not model both with one generic per-million price. From **February 1, 2027**, AWS describes protected resource, request and premium-request charges instead. CloudFront flat-rate plans also include WAF; compare plan terms and actual usage.[^3]

Account for CloudFront or other protected resources, egress, logging, and any Shield Advanced subscription. Review the specific DDoS cost-protection terms; do not assume every attack-related charge is waived.[^6]

---

### A3. Azure WAF: gateway and edge options

Application Gateway WAF v2 has a gateway-hour charge and capacity charges; outbound data transfer is separate. Azure's pricing page states that WAF pricing is included with Front Door Premium, while its separate policy and rule pricing describes Front Door Classic. Service limits are not automatically overage pricing.[^4] Price the chosen region, SKU, data, availability and any separate Azure DDoS Protection tier.[^7]

---

### A4. F5: BIG-IP VE and Distributed Cloud

F5 offers distinct tracks: self-managed **BIG-IP VE** and SaaS-delivered **F5 Distributed Cloud (XC)**.[^5] [^app-7]

* **BIG-IP VE:** compare available perpetual, subscription and consumption licensing with the actual modules, capacity, support and HA required. Existing AS3 declarations, iRules, Terraform/Ansible automation and runbooks may be reusable after compatibility testing—not automatically portable unchanged. Include VM, cross-zone networking, egress, logging and engineering costs. Check F5's current licensing and lifecycle terms.[^app-8] [^app-9]
* **XC:** evaluate its separate SaaS control plane for multi-cloud and on-premises workloads. Confirm packages, customer-edge deployment, request allowances, add-ons, support, marketplace offers and commitment eligibility in the actual proposal.[^app-10] [^app-11] Centralization may reduce duplicate policy work but does not guarantee all other WAF policies or cloud networking can be eliminated.
* **Adjacent AI governance:** F5 AI Gateway and partner offerings may be relevant to AI traffic, but are separate from SwagWAF and must be compared with each vendor's AI controls and the selected SKU. Validate guardrails, integrations and token savings against the workload rather than assuming a published percentage applies.[^app-13] [^app-14] [^app-15]

---

### A5. Financial and operational comparison

| Dimension | Cloudflare | AWS WAF | Azure WAF | BIG-IP VE | F5 XC | SwagWAF |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Model** | Domain plans or negotiated contract; optional services | Usage-based or eligible CloudFront flat-rate plan | Selected gateway/edge SKU and consumption | License and self-managed infrastructure | SaaS agreement and selected deployment | No SwagWAF license fee; requires BIG-IP |
| **Budget questions** | Contract, add-ons, origin and telemetry | Applicable date, premium requests, infrastructure | Gateway capacity, requests, data and tier | Modules, HA, VM, egress, support | Contract allowances, nodes and add-ons | Existing capacity, engineering, logging, testing and support |
| **Attack-cost exposure** | Check edge terms plus downstream costs | Check applicable plan and Shield terms | Check chosen edge/gateway and DDoS tier | Capacity saturation and supporting infrastructure | Check contracted mitigation and allowances | Not an edge DDoS service; size BIG-IP and upstream controls |
| **Operations** | Edge policy plus origin integration | AWS control plane; CloudFront supports external origins | Azure control plane; Front Door supports external origins | Familiar BIG-IP skills where applicable; cloud skills still needed | Separate XC skills and control plane | Customer-owned configuration, tuning and validation |

### A6. Total cost: operational leverage and human capital

A full total cost of ownership (TCO) comparison includes the value of reusing existing F5 skills and automation as well as added platform, training, support, infrastructure and engineering costs. Test the hypothesis against the organization's actual workloads rather than assuming a winner.

#### 1. High Opportunity Cost of Cloud SMEs ("Architects vs. Firefighters")
* **Multi-Cloud Complexity Tax:** AWS (ALB, CloudFront, AWS WAF, Route 53) and Azure (Application Gateway, Front Door, Azure WAF, Azure DNS) rely on fundamentally different L4–L7 architectures, rule languages, and scaling behaviors.
* **Protecting High-Value Talent:** Senior cloud architects capable of mastering L4–L7 nuances across both AWS and Azure are scarce and expensive. Assigning them to day-to-day WAF rule tuning, false-positive triage, and multi-cloud incident firefighting diverts them from strategic cloud architecture and application modernization.

#### 2. Reusing Established F5 DevSecOps & LTM/GTM Muscle Memory
* **Control & Automation Reuse:** Organizations with mature F5 LTM and GTM/DNS practices can assess their existing AS3 declarations, Terraform/Ansible pipelines, iRules and policies for reuse on BIG-IP VE. Validate compatibility, licensing and cloud-specific networking.
* **Shared Runbooks:** SecOps and NetOps can standardize telemetry, troubleshooting and change processes where products and deployments allow. XC and an additional edge provider still have distinct workflows.

#### 3. Insulating Budgets from Buried Cloud Consumption Meters
* **Native Cloud Meter Sprawl:** Native cloud L4–L7 stacks bury recurring OpEx inside interlocking consumption meters—including TLS handshake compute, persistent connection counts, Load Balancer/Application Gateway Capacity Units (LCUs/CUs), Web ACL Capacity Units (WCUs), cross-AZ traffic processing, and data egress fees.
* **Consolidated L4–L7 Footprint:** A properly licensed and designed BIG-IP deployment may consolidate load balancing, DNS failover and WAF functions. Verify each entitlement and include the remaining cloud meters, HA and operational cost; fixed software pricing does not imply fixed total cost.

Use the same measurements for every option: hours per change and incident, training and on-call coverage, policy deployment and recovery time, licensing and consumption, and improvements delivered. Include the effort to operate any combination of edge and origin tools.

---

### Appendix Footnotes

[^app-7]: F5 Distributed Cloud WAF Overview & Deployment Models: https://www.f5.com/products/distributed-cloud-services/waf-for-distributed-cloud
[^app-8]: F5 BIG-IP VE Perpetual Licensing Lifecycle (Version Plus transitioning to Version Select): https://my.f5.com/manage/s/article/K15643
[^app-9]: F5 BIG-IP VE Subscription & Flex Consumption Program (FCP) Licensing: https://www.f5.com/products/get-f5/subscription
[^app-10]: F5 Distributed Cloud Services Packages (Essentials vs. Enterprise): https://www.f5.com/products/get-f5/compare
[^app-11]: F5 Distributed Cloud AWS Marketplace Listing & PAYG Base Rates: https://aws.amazon.com/marketplace/pp/prodview-cn54su2icbkkc
[^app-13]: F5 AI Gateway Architecture (Model Gateway, MCP Gateway & AI Guardrails): https://www.f5.com/products/ai-gateway
[^app-14]: F5 AI Gateway Enterprise Governance & Token Optimization Overview: https://www.f5.com/company/blog/f5-ai-gateway-single-control-point-for-all-enterprise-ai
[^app-15]: F5 Distributed Cloud App Stack & Turnkey AI-in-a-Box Deployment Overview: https://www.f5.com/company/blog/put-control-and-security-where-your-ai-applications-are
