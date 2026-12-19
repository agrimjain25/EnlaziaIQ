# Scheme Source Checks

## 1. Overview

This document records source checks for the public-benefit scheme packs used by EnlaziaIQ.

The checks compare the configured eligibility conditions with the official material referenced in each scheme pack.

The original source-check pass was recorded on 14 December 2026.

The project team reports that all 26 scheme packs and their configured document requirements subsequently underwent internal and external review.

| Item | Details |
|---|---|
| Project | EnlaziaIQ |
| Scheme packs | 26 |
| Initial source-check date | 14 December 2026 |
| External reviewer | Rudraksh Gupta |
| External review date | 18 December 2026 |
| Reported review status | Completed |

Review records are maintained in [Scheme Rule Review Worksheets](RULE_REVIEW_WORKSHEETS.md).

The review does not constitute government certification or endorsement.

---

## 2. Source-Check Method

The initial source-check process compared the encoded conditions with the information available in the referenced government documents and pages.

The team recorded the following information.

- Official source references.
- Eligibility conditions described in the source.
- Conditions represented in the scheme pack.
- Differences between the source and the encoded rules.
- Scope restrictions and exceptions.

A condition not found in a particular source does not automatically mean that the condition is incorrect. Other applicable guidelines or circulars may contain additional requirements.

---

## 3. Source-Check Findings

The table below preserves the findings from the initial source-check pass.

| Scheme | Source recorded | Findings recorded | Scope and considerations |
|---|---|---|---|
| PM Fasal Bima Yojana | PIB release, Ministry of Agriculture, PRID 1739993 | The source describes coverage for farmers growing notified crops in notified areas. | Tenant/sharecropper status and bank-account requirements were not established by the referenced text. |
| Kisan Credit Card | RBI Commercial Banks KCC Directions, 2026 | The recorded source describes owner cultivators, tenant farmers, oral lessees and sharecroppers. | The initial check identified questions about age limits, bank-account conditions, defaulter exclusions and the directions' effective date. Applicability depends on the lending institution and relevant period. |
| PM-KUSUM | PIB explainer on PM-KUSUM | The source describes Component B support for standalone solar pumps in off-grid areas. | Land-record conditions were not established by the referenced explainer. Scheme-period information requires the applicable official guidance. |
| Agriculture Infrastructure Fund | Operational Guidelines hosted on pmkisan.gov.in | The source describes eligible farmers, FPOs, PACS, agri-entrepreneurs, start-ups and other beneficiaries. | The ₹2 crore limit was recorded in connection with benefits such as interest subvention and credit guarantees. Larger loans may be treated differently. Financing-period conditions require the applicable guideline. |
| Post-Matric Scholarship for SC Students | Ministry of Social Justice guideline, March 2021 | The referenced guideline identifies Scheduled Caste eligibility and a parental-income threshold of ₹2.5 lakh. | Study-level restrictions, other-scholarship conditions, citizenship and the applicable academic period require consideration under the relevant guidance. |
| Indira Gandhi National Old Age Pension Scheme | PIB NSAP backgrounder, November 2025 | The source describes an age threshold of 60 years and BPL-family eligibility. | The citizenship condition was not established by the referenced passage. |
| Annapurna Scheme | PIB NSAP backgrounder, November 2025 | The source describes support for eligible older persons who are not receiving the relevant pension. | Age and BPL conditions must be interpreted using the applicable scheme guidance. |

---

## 4. Scheme Sources

The configured source URL for each scheme is stored in

`backend/data/schemes.json`

Built-in scheme definitions are maintained in

`build_data.py`

The source catalogue includes government guidelines, explanatory publications and official portal pages.

Some packs reference portal homepages. These pages can help users find programme information, while detailed eligibility checks may require specific operational guidelines.

### Schemes with portal-level references in the initial check

- PM-YASASVI
- National Means-cum-Merit Scholarship
- PM-Vidyalaxmi
- Rashtriya Vayoshri Yojana
- Senior Citizens' Savings Scheme
- Pradhan Mantri Suraksha Bima Yojana
- PM Mudra Yojana
- Stand-Up India
- CGTMSE
- PM Formalisation of Micro Food Processing Enterprises
- Startup India Seed Fund Scheme

The configured references should be interpreted within the scope of each pack.

---

## 5. Additional Scheme References

The source catalogue also includes references for

- PM-KISAN Samman Nidhi
- PM-USP Central Sector Scholarship
- Ayushman Vay Vandana
- Atal Pension Yojana
- Prime Minister's Employment Generation Programme
- Lek Ladki Yojana
- PM Kisan Maan-Dhan Yojana
- Pragati Scholarship

Scheme-specific conditions and limitations are recorded in the corresponding pack notes.

---

## 6. Review Status

The project team reports that all 26 scheme packs and their configured document requirements were reviewed by the team and an external reviewer.

| Item | Details |
|---|---|
| External reviewer | Rudraksh Gupta |
| Review date | 18 December 2026 |
| Reported review scope | Scheme rules and configured document requirements |
| Reported status | Completed |

The initial source-check findings above describe the earlier review pass.

The review applies to the scope examined by the team and external reviewer.

Review of a prototype's encoded rules does not guarantee government approval of an application.

---

## 7. Scheme Scope and Limitations

The prototype evaluates the conditions encoded in each scheme pack.

Some schemes cover specific application scenarios, beneficiary groups or programme components.

Relevant limitations can include

- Geographic exceptions.
- Application-cycle requirements.
- Renewal conditions.
- Institution-specific conditions.
- Programme availability.
- Document requirements.
- Selection limits and additional government checks.

The source catalogue and scheme notes provide context for these restrictions.

Document-readiness checks evaluate supplied or extracted information. They do not authenticate government-issued certificates.

---

## 8. Source Maintenance

Government guidance may change over time.

EnlaziaIQ maintains source URLs and version information with the scheme packs.

The rule-maintenance workflow can monitor configured sources and propose changes for human review.

When a source or rule changes, the team should assess the affected pack and update the corresponding review record.

Automated checks help detect implementation inconsistencies. They do not establish that a rule is legally or administratively correct.

---

## 9. Related Files

- [Scheme Rule Review Worksheets](RULE_REVIEW_WORKSHEETS.md)
- [Scheme Scope](SCOPE.md)
- [Rule Maintenance](AUTOPILOT.md)
- [Scheme Data](../backend/data/schemes.json)
- [Document Requirements](../backend/data/document_rules.json)
- [Built-in Scheme Definitions](../build_data.py)

---

## 10. Disclaimer

EnlaziaIQ is an independent public-benefits assistance prototype.

Its eligibility results reflect the conditions encoded in the configured scheme packs.

Official eligibility determinations, document acceptance and application decisions remain with the responsible government authorities or institutions.