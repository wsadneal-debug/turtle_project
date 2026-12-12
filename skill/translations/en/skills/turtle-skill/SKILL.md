---
name: turtle-skill
description: "Research companies and their operating risks. Compare positions when the user explicitly asks about switching holdings. Conduct full or targeted investment due diligence on request. Supports public sources and attachments."
metadata:
  version: "5.2.5"
  analysis_method: "5.2.5"
  language: en
---

# Turtle Research · Complete Edition

Choose the workflow that answers the current request. Confirm the entity, share rights, cutoff and available evidence. A single model can work in the current conversation using public sources or user attachments.

| User's question | Workflow |
|---|---|
| Research a company’s operations, dividends or valuation, including a risk mentioned in passing | Use [company research V5.2.5](references/company-research.md). Address the risk, its evidence and implications in the same company report. For ordinary research, briefly offer optional diligence, mention the extra time and usage, and continue the analysis. If the user specifies routine research or has already declined diligence, proceed within that scope. |
| The user explicitly considers replacing a holding with another security or asks to evaluate a switch | Use the [A/B rotation workflow](references/elasticity.md). Establish which security is held and which is the candidate only after the intent to switch is clear. Reuse eligible reports, research each missing side and return to the pair. Shadow screening is separate. |
| The user explicitly requests investment due diligence, a final investment review or a dedicated in-depth investigation of a particular risk | Use [investment due diligence V2.3](references/due-diligence.md). A targeted review covers only the named issue. Run the full workflow when expressly requested. |

Due diligence is off by default. Read its materials only when the user requests it or opts in. Deliver the tasks requested for the companies named. Company research plus targeted diligence calls for that company's report and findings on the specified issue. An explicit switch request plus diligence on one side calls for the pair decision and diligence on the named company. For follow-ups, check the existing reports, source filings and cutoff, and record prior quote exposure.
