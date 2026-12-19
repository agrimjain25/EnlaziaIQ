# Third-Party Notices

EnlaziaIQ uses third-party software libraries, AI services, fonts and visual assets. This document records their attribution, applicable licenses and role in the project.

## 1. Software Dependencies

| Component | Purpose | License |
|---|---|---|
| Python | Backend runtime | [Python License](https://docs.python.org/3/license.html) |
| Starlette | Backend API framework | [BSD-3-Clause](https://github.com/encode/starlette/blob/master/LICENSE.md) |
| Pydantic | Request validation | [MIT](https://github.com/pydantic/pydantic/blob/main/LICENSE) |
| Uvicorn | ASGI application server | [BSD-3-Clause](https://github.com/encode/uvicorn/blob/master/LICENSE.md) |
| python-multipart | Multipart request processing | [Apache-2.0](https://github.com/Kludex/python-multipart/blob/master/LICENSE.txt) |
| pypdf | PDF text extraction | [BSD-3-Clause](https://github.com/py-pdf/pypdf/blob/main/LICENSE) |
| pytest | Python testing | [MIT](https://github.com/pytest-dev/pytest/blob/main/LICENSE) |
| httpx | HTTP testing | [BSD-3-Clause](https://github.com/encode/httpx/blob/master/LICENSE.md) |
| Node.js | JavaScript test execution | [Node.js License](https://github.com/nodejs/node/blob/main/LICENSE) |

Runtime dependencies are specified in `requirements.txt`.

Development and testing dependencies are specified in `requirements-dev.txt`.

Each third-party component remains subject to its respective license.

## 2. Google Gemini API

EnlaziaIQ optionally integrates with the Google Gemini API.

The integration supports

- Structured fact extraction from user descriptions.
- Extraction of visible document fields with user consent.
- Explanation drafting.
- Selection of permitted agent actions.
- Assistance with rule drafting and review.

Eligibility outcomes are determined by the application's deterministic rules engine.

Gemini cannot directly override eligibility results.

The API integration requires a privately configured API key. API keys are excluded from the public repository.

Use of the Gemini API is subject to Google's applicable service terms.

References

- [Gemini API Documentation](https://ai.google.dev/gemini-api/docs)
- [Gemini API Terms](https://ai.google.dev/gemini-api/terms)

## 3. Typography

The interface uses the following typefaces.

| Typeface | License | Source |
|---|---|---|
| Sora | SIL Open Font License 1.1 | [Google Fonts](https://github.com/google/fonts/tree/main/ofl/sora) |
| Instrument Serif | SIL Open Font License 1.1 | [Google Fonts](https://github.com/google/fonts/tree/main/ofl/instrumentserif) |
| JetBrains Mono | SIL Open Font License 1.1 | [JetBrains Mono](https://github.com/JetBrains/JetBrainsMono) |

The typefaces remain subject to their respective font licenses.

## 4. Country Flag Icons

The SVG flag assets in `frontend/assets/flags/` are from the flag-icons project.

These assets support the jurisdiction coverage selector.

- Project — [flag-icons](https://github.com/lipis/flag-icons)
- License — [MIT License](https://github.com/lipis/flag-icons/blob/main/LICENSE)
- Copyright — Copyright (c) 2013 Panayiotis Lipiridis

The upstream copyright and permission notice must be retained when redistributing these assets.

## 5. Project Artwork and Design

The EnlaziaIQ visual assets were created by the project team leader using AI-assisted image generation and manual design work.

The team leader developed the final designs in Canva, including visual composition, refinement and branding.

| Asset | Creation Process |
|---|---|
| `frontend/assets/hero.jpg` | Generated using Google Gemini and manually redesigned in Canva by the team leader. |
| `frontend/assets/logo.jpg` | Created using Google Gemini and ChatGPT image generation, then manually redesigned in Canva by the team leader. |
| `frontend/assets/mark.jpg` | Created using Google Gemini and ChatGPT image generation, then manually redesigned in Canva by the team leader. |

AI tools assisted with the initial visual material. The final artwork reflects the team leader's own design decisions and Canva editing work.

The following tools were used in the artwork creation process.

- [Google Gemini](https://gemini.google.com/)
- [ChatGPT](https://chatgpt.com/)
- [Canva](https://www.canva.com/)

## 6. Government Scheme Information

EnlaziaIQ references official government sources for public-benefit scheme information.

Scheme references and eligibility conditions are recorded in

`backend/data/schemes.json`

The built-in scheme definitions are maintained in

`build_data.py`

The prototype contains 26 India-focused scheme packs.

The scheme rules and document requirements have been reviewed by the project team and an external reviewer.

Review documentation is maintained in

`docs/RULE_REVIEW_WORKSHEETS.md`

Source-check findings and scheme-specific limitations are documented in

- [Source Checks](docs/SOURCE_CHECK.md)
- [Scheme Scope](docs/SCOPE.md)
- [Rule Review Worksheets](docs/RULE_REVIEW_WORKSHEETS.md)

The eligibility engine evaluates the conditions encoded in each scheme pack.

Some packs cover specific application categories or scenarios. Their scope and limitations are documented in the scheme notes.

The review process does not constitute government certification or endorsement.

Government source materials remain subject to their respective terms.

EnlaziaIQ is an independent prototype and has no official affiliation with the Government of India.

## 7. Project Code and Development History

EnlaziaIQ development began on 7 December 2026 during the Zyrelyx Global AI Hackathon submission window.

The project was developed by the team throughout the hackathon period.

Code written by the team from 7 December onward was reused, refined and integrated as the project progressed.

The team iteratively developed the eligibility engine, agent workflows, application preparation features, document checks, testing tools and interface.

The development process included AI-assisted work where applicable, with the team responsible for integrating, reviewing and testing the resulting implementation.

## 8. External Services and Development Tools

| Service or Tool | Use |
|---|---|
| Google Gemini | AI-assisted artwork creation and optional application model integration. |
| ChatGPT | AI-assisted artwork creation. |
| Canva | Manual artwork redesign and branding. |
| GitHub Actions | Automated testing and continuous integration. |
| Docker | Application packaging and deployment. |

External services remain subject to their respective terms.

## 9. Hackathon Information

EnlaziaIQ is a participant project for the [Zyrelyx Global AI Hackathon](https://zyrelyx-global-ai-hackathon.devpost.com/).

The project is independent of the hackathon organizer.

## 10. License Information

Third-party software and assets remain subject to their respective licenses.

Applicable copyright and license notices must be retained when distributing third-party components.

The flag-icons license notice is available at

[flag-icons MIT License](https://github.com/lipis/flag-icons/blob/main/LICENSE)