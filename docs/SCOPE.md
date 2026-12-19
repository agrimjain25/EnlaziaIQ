# Scheme Scope and Limitations

## 1. Overview

EnlaziaIQ evaluates public-benefit eligibility using configurable scheme packs.

The current prototype contains 26 India-focused scheme packs.

This document describes the implemented scope and limitations of the first six packs. The remaining packs contain their scope notes in `backend/data/schemes.json`.

The project team reports that the scheme rules and configured document requirements were reviewed internally and by an external reviewer.

The review applies to the implemented scope of each pack.

## 2. Scheme Scope

### 2.1 PM-KISAN Samman Nidhi

| Item | Details |
|---|---|
| Scheme ID | `pmkisan` |
| Pack version | 0.2 |
| Category | Agriculture |
| Scope | Farmer-family eligibility |

**Encoded conditions**

- Cultivable land appears in the family’s land records.
- Land ownership meets the configured cut-off or inheritance condition.
- The applicant meets the income-tax exclusion condition.
- The family meets the government-service and pension exclusion conditions.
- The family meets the public-office exclusion condition.
- The family meets the registered-professional exclusion condition.

**Limitations**

- Land-record exceptions for North-Eastern states and Jharkhand are not modelled.
- Institutional landholders are outside the configured scope.
- The result reflects the encoded conditions and does not establish government approval.

### 2.2 PM-USP Central Sector Scholarship

| Item | Details |
|---|---|
| Scheme ID | `csss` |
| Pack version | 0.2 |
| Category | Education |
| Scope | Fresh scholarship applications |

**Encoded conditions**

- The applicant is a student.
- The applicant meets the Class XII percentile condition.
- The applicant attends a regular course at a recognized institution.
- The applicant does not receive another scholarship or fee waiver.
- Annual family income does not exceed ₹4,50,000.

**Limitations**

- Renewal applications are outside the implemented scope.
- Scholarship selection is subject to available slots and applicable selection procedures.
- Meeting the encoded conditions does not guarantee an award.

### 2.3 Ayushman Vay Vandana

| Item | Details |
|---|---|
| Scheme ID | `vayvandana` |
| Pack version | 0.2 |
| Category | Health |
| Scope | Age-based eligibility for individuals aged 70 or above |

**Encoded conditions**

- The applicant is aged 70 or above.

**Limitations**

- The pack references the age recorded in Aadhaar.
- Family-shared coverage arrangements are outside the encoded eligibility check.
- State participation and additional administrative checks are not modelled.

### 2.4 Atal Pension Yojana

| Item | Details |
|---|---|
| Scheme ID | `apy` |
| Pack version | 0.2 |
| Category | Pension |
| Scope | New enrolment eligibility |

**Encoded conditions**

- The applicant is aged 18–40.
- The applicant has a bank account.
- The applicant meets the income-taxpayer restriction for new enrolments.
- The applicant meets the encoded Indian citizenship condition.

**Limitations**

- Contribution amounts and schedules are not calculated.
- Pension selection and payment frequency are outside the eligibility evaluation.
- The complete enrolment and administrative process is not modelled.

### 2.5 Prime Minister’s Employment Generation Programme

| Item | Details |
|---|---|
| Scheme ID | `pmegp` |
| Pack version | 0.1 |
| Category | Enterprise |
| Scope | New manufacturing projects |

**Encoded conditions**

- The applicant is at least 18 years old.
- The project is a new unit.
- The project falls within the manufacturing scenario.
- Project cost does not exceed ₹50 lakh.
- Projects above ₹10 lakh meet the configured Class VIII education condition.

**Limitations**

- The pack covers the manufacturing example.
- The negative list of activities is not modelled.
- Applicant-category subsidy rates are not calculated.
- Bank appraisal and prior-assistance checks are outside the current evaluation.
- Additional programme conditions may apply.

### 2.6 Lek Ladki Yojana

| Item | Details |
|---|---|
| Scheme ID | `lek_ladki` |
| Pack version | 0.1 |
| Category | Welfare |
| Scope | Maharashtra beneficiary scenario |

**Encoded conditions**

- The family resides in Maharashtra.
- The girl child meets the configured birth-date condition.
- The family holds a Yellow or Orange ration card.
- Annual family income is at most ₹1 lakh.
- The beneficiary has a bank account.
- The configured family-composition conditions are met.
- Family-planning evidence is considered at the applicable instalment stages.

**Limitations**

- The pack covers the configured baseline conditions.
- Stage-specific requirements and household exceptions are not fully modelled.
- Additional documentation and administrative checks may apply at individual instalment stages.

---

## 3. Eligibility Outcomes

The rules engine evaluates the conditions encoded in each scheme pack.

| Outcome | Meaning |
|---|---|
| Eligible | The supplied facts satisfy the applicable encoded conditions. |
| Not eligible | At least one applicable encoded condition is not satisfied. |
| Unknown | Required information is missing or unresolved. |

An eligible result applies to the conditions represented in the pack.

Government authorities and implementing institutions retain responsibility for official eligibility determinations and application decisions.

## 4. Document Readiness

EnlaziaIQ evaluates supplied document information against configured scheme requirements.

Checks can include

- Document presence.
- Issue dates and validity periods.
- Issuing authorities.
- Required signatures and stamps.
- Name consistency.
- Agreement between document values and profile information.

The project team reports that the configured document requirements were reviewed internally and externally.

Document-readiness checks do not authenticate certificates or guarantee acceptance by the issuing authority.

## 5. Review Status

| Item | Details |
|---|---|
| Internal review | Completed, as reported by the project team |
| External reviewer | Rudraksh Gupta |
| External review date | 18 December 2026 |
| Reported review scope | Scheme rules and configured document requirements |

See [Scheme Rule Review Worksheets](RULE_REVIEW_WORKSHEETS.md) for the review summary.

Source-check information is available in [Scheme Source Checks](SOURCE_CHECK.md).

## 6. Scheme Data

The built-in scheme definitions are maintained in `build_data.py`.

The generated scheme catalogue is stored in `backend/data/schemes.json`.

Document-check configurations are stored in `backend/data/document_rules.json`.

Each scheme pack includes its configured rules, source reference, version and scope notes.

## 7. Additional Schemes

The remaining scheme packs follow the same structure.

Their individual conditions and limitations are available in the `note` and `rules` fields of `backend/data/schemes.json`.

## 8. Related Documentation

- [Scheme Source Checks](SOURCE_CHECK.md)
- [Scheme Rule Review Worksheets](RULE_REVIEW_WORKSHEETS.md)
- [System Architecture](ARCHITECTURE.md)
- [Project README](../README.md)