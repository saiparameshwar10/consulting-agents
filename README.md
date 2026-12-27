# Consulting agents

A multi-agent system that works a business case the way a consulting team would. Strategy, finance and operations agents argue over the same evidence, a critic settles their conflicts, and a writer turns the result into a GO, NO-GO or PILOT recommendation with a citation behind every claim.

The case: should a global fashion retailer add a "style pack" subscription (curated boxes, try before you buy) to its online business while keeping its stores? The system recommended a pilot.

Built in Python with Claude Sonnet and Haiku. There is a [visual write-up on my site](https://www.saiparameshwar.online/projects/ai-consulting-firm/).

## How it works

Plain code builds the evidence, and the agents only reason over it. They never do arithmetic, and they can only cite evidence that has an ID.

```mermaid
flowchart TD
    A[Case brief] --> B[RAG index]
    A --> C[Knowledge graph<br/>38 typed edges]
    D[8 financial workbooks] --> B
    D --> E[Financial ledger<br/>every number to its cell]
    B & C & E --> F[Shared evidence]
    F --> P[Planner<br/>picks the agents]
    P --> S[Strategy]
    P --> N[Finance]
    P --> O[Operations]
    S & N & O --> V[Code checks<br/>citations and numbers]
    V --> K[Critic]
    K -- finds a gap, up to 3 rounds --> P
    K --> H[Human review]
    H --> W[Writer]
    W --> R[GO / NO-GO / PILOT]
```

- **Knowledge graph.** An edge is kept only if its supporting quote appears word for word in exactly one paragraph of the brief. Three edges are analyst judgments and are labeled that way.
- **Financial ledger.** Growth, margins and liquidity are computed in code, and each value keeps its source cell. Code also checks the brief against the workbooks and flags where they disagree.
- **Citation checks.** Code flags any citation that doesn't exist and any number that matches no evidence.
- **Cost controls.** The shared evidence is prompt-cached, rounds and spend are capped, and every call is logged with its tokens, latency and cost.

## Results

Four setups, six tasks, one run each (24 runs). Scoring is done in code, with no LLM judge.

| Setup | Factual accuracy | Valid citations | Numbers with no source | Cost per run | Latency |
|---|---|---|---|---|---|
| Single LLM call | 80% | 72% | 2% | $0.03 | 14 s |
| Multi-agent + RAG | 97% | 100% | 3% | $0.30 | 115 s |
| Multi-agent + GraphRAG | 97% | 100% | 8% | $0.28 | 107 s |
| GraphRAG with a planner | 100% | 100% | 2% | $0.27 | 131 s |

- **The graph helped where facts were spread out.** On the multi-hop task, accuracy went from 80% to 100%. On single-fact lookups it added little.
- **Smaller models were enough for the specialists.** Moving them to Haiku cut cost per run by 45% with no accuracy loss, tested on two tasks.
- **Prompt caching halved the cost.** With caching off, a run went from $0.30 to $0.59 on the same two tasks.

### What these numbers don't show

- Each cell is a single run on one case, so small differences between setups may be noise.
- Factual accuracy means required keywords are present. It is a rough measure.
- One of the two number-matching tasks scored zero for every setup. The agents found the discrepancies but didn't reproduce the reference value within tolerance. We haven't worked out whether the answers or the scorer are at fault.
- In the comparison runs, the long recommendation was cut off by an output limit. We raised the limit and regenerated the final recommendation, but did not rerun the comparison.

An earlier full run looked fine but wasn't: every specialist reply had been cut off mid-JSON and recorded as zero findings, and the writer still produced plausible memos. The execution log gave it away, because output tokens matched the cap exactly. The results above are from the corrected run.

## Run it

The real case files aren't included because they are course material. You can run the whole pipeline on synthetic files, for free, with stub agents:

```bash
pip install -r requirements.txt
python make_sample_data.py
jupyter notebook consulting_agents.ipynb
```

Without an `ANTHROPIC_API_KEY`, the notebook falls back to dry-run mode. That exercises the plumbing, and its scores mean nothing. With a key and the real case files, a full run takes about 25 minutes and cost about $7 at November 2026 prices.

## Credits

A team project at UT Austin with Zach Waldbusser, Arvind Madhavan, Chinmay Anand S and Austin Boyd-Boisvert. Zach's notebook, with the retrieval and financial analysis, was the foundation. I expanded both, and built out the knowledge graph, the agents and workflows, the evaluation and the cost tests, using Claude as a coding assistant.
