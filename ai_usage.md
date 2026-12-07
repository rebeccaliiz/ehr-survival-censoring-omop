# AI Usage

## Tools Leveraged

- ChatGPT 5.5
- Pycharm IDE
- Terminal

## Getting Started

I started by asking ChatGPT 5.5 which research question would be the most strategic to answer to confirm my own assumption. I chose the EHR survival with censoring research question as censoring is something I am also learning, so I thought it best to lead an AI into learning alongside me. 

To organize myself around an approach, I asked it to provide the initial file and folder setup for the repository. I then created a PyCharm project repo locally using terminal to set up the initial skeleton GPT suggested. 

## Overall Approach and Methods

I had some back and forth about the research topic to orient myself around the types of questions a researcher could ask, key concepts, and general reasoning needed to answer various types of questions. I had GPT provide a detailed glossary of terms with various examples. While GPT is excellent at analyzing the topic, it does not fare well logically when handling so many interdependent variables. I wrote the overall reasoning workflow myself to keep the GPT on task and to simplify its approach. Hence why you'll see the mermaid diagrams in the SKILL.md Core Reasoning section (please note these may not at all be helpful for training an Agent... I'm actually not sure how this would go and I didn't take the time to test it but I wanted to include the mermaid diagrams as a visual reference).

From there once I had enough back and forth with GPT, I asked it to formulate the various files I wanted, adding a few in for OMOP mapping, researcher input checklist, and the glossary piece it gave me before. I cycled through several rounds of review and edits, asking GPT to provide reasoning for each piece (chunk by chunk) and recommendations for how Agents best follow instructions. I asked explicitly for systematic approaches to organizing nuanced classifications and orders of operations around topics such as intercurrent and competing events, censoring, endpoint-specific observability, mortality coverage, assumptions versus directly observed evidence, and the conditions under which an agent should proceed, propose a provisional assumption, or stop and request researcher clarification. I then reviewed how each of those decisions should flow through the Skill instructions, configuration variables, implementation logic, validation checks, and researcher-facing limitations rather than existing only as conceptual guidance.

## Where AI was Useful 

ChatGPT helped me explore relevant terminology, structure the Skill package, draft reference materials, brainstorm edge cases, compare censoring approaches, and scaffold the Python implementation and validation code. It was particularly useful for quickly generating an initial structure that I could review and refine.

## Where I Used My Own Judgement

My own judgment was most important in defining the reasoning workflow (especially around explicit determinants like the role of death) and deciding what the agent should and should not infer. I framed censoring as an estimand, observability, and data-provenance problem rather than only a statistical coding task. I put the most effort into thoroughly describing the relevant terms, considerations, necessary variables, and instructions for framing assumptions to ensure that an Agent learning from this Skill can accurately understand the research question being asked, assign meaning to data it retrieves, and thoughtfully structure its responses and analysis back to the researcher. I also separated EHR activity from external mortality ascertainment, distinguished observed data from assumptions and unresolved uncertainty, and defined when the agent should proceed, use a provisional assumption, or request researcher clarification. To put together all of the contents that went into this skill, I'd refer to GPT for inspiration and then complete logical statements, edge cases, considerations, and frameworks using my own knowledge and logical analysis based on the complex nature of the problem. While GPT and my own experience could prepare me for the myriad types of questions a researcher may ask paired with seemingly infinite study scenarios, it took my own human reasoning to describe a clear path for the reasoning workflow. 

## Test Data 

I used AI to scaffold synthetic test data representing cases such as death after last EHR activity, death before index, activity after death, and events occurring after a proposed censoring date. I ran these examples through the derivation and validation scripts to compare the results with the expected output with the first pass of the code (created with GPT based on my prompts). Edge cases were properly identified. However, the code is intended to demonstrate the reasoning and validation approach rather than serve as production-ready software; and I did not formally test the overall Skills deployment with an actual Agent. 

## Final Reflection

Overall I am satisfied with the way I have broken down the problem and structured the assets, examples, references (especially the reasoning workflows), scripts, and main README.md. I used my knowledge of OMOP, clinical datasets, clinical researcher needs, and AI training to best capture the key complexities in censoring and survival analysis. My main concern is that I perhaps overexplained in parts in a way that could easily confuse an Agent if not simplified, condensed, and with clear direction added to help an Agent navigate through the materials. If given more time I would focus more on a structured workflow and also empower myself with learning additional recommendations for what makes Skills deployments successful. 

## Gratitute

Extremely fun activity. Thank you for the challenge!!