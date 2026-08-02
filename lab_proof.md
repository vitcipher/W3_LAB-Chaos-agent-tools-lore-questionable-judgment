# Lab Proof — Normal Objects Creative Complaint Handler
# Vittal Navale

## Code / Workflow

- Entry point: [normalobjects_langchain.py](normalobjects_langchain.py)
- Stack: `langchain` 1.3.14 + `langchain-openai` 1.4.1 + `langgraph`'s `create_agent` (requires Python ≥3.10; run on Python 3.13.9), model `gpt-4o-mini`.
- Four tools (`consult_demogorgon`, `check_hawkins_records`, `cast_interdimensional_spell`, `gather_party_wisdom`) built with `langchain_core.tools.tool`, each returning data from a hardcoded, inspectable source (a fixed dict or a fixed list + `random`) so every tool output can be checked against its source in the code.
- Agent built with `create_agent(model, tools, system_prompt=...)`, run via `agent.invoke({"messages": [...]})`. The system prompt explicitly instructs the model to ground its final answer in tool output and not invent lore.

## Query

```
There's a portal to another dimension in my closet and my Christmas lights won't stop flickering. Please advise.
```

## Tool Evidence (captured from a live run)

The agent chose to call two tools, in this order:

**1. `check_hawkins_records({'query': 'portal'})`**
```
Hawkins Lab File 77-B: A gate to the Upside Down was opened beneath the lab in 1983. Containment status: questionable.
```
Traceable to source: this is the exact hardcoded string under the `"portal"` key in the `records` dict in `check_hawkins_records` ([normalobjects_langchain.py:47](normalobjects_langchain.py#L47)). The tool matched because the query `"portal"` (lowercased) contains the key `"portal"`.

**2. `consult_demogorgon({'complaint': 'Christmas lights flickering'})`**
```
The Demogorgon roars and knocks over your filing cabinet. Complaint acknowledged, apparently.
```
Traceable to source: this is one of exactly 3 hardcoded strings in `consult_demogorgon`'s `responses` list ([normalobjects_langchain.py:32-36](normalobjects_langchain.py#L32-L36)), selected by `random.choice()`.

## Final Output

> It looks like you've got a couple of chaotic situations happening!
>
> First off, I checked the Hawkins National Laboratory records about portals and found File 77-B, which states that a gate to the Upside Down was opened beneath the lab in 1983, and its containment status is deemed "questionable." This suggests that your closet may indeed be a portal to the Upside Down, which is quite troubling!
>
> As for your flickering Christmas lights, the Demogorgon had a rather chaotic response: it roared and knocked over a filing cabinet! This implies that your lights may be reacting to some otherworldly disturbances, possibly linked to the portal in your closet.
>
> To resolve these issues, I recommend checking if there's any strange energy around the lights, and perhaps consider some protective measures for your closet. Would you like me to cast an interdimensional spell to help stabilize the situation?

## Verify — Tracing the Answer to Evidence

- The claim "a gate to the Upside Down was opened beneath the lab in 1983... containment status questionable" is a near-verbatim quote of the `check_hawkins_records` tool output, which is itself a fixed string in the code (not model-generated). ✅ Grounded.
- The claim "the Demogorgon roared and knocked over a filing cabinet" is a direct restatement of the `consult_demogorgon` tool output, one of 3 fixed strings selectable only via `random.choice()`. ✅ Grounded.
- The sentence linking the flickering lights to "otherworldly disturbances... possibly linked to the portal" and the suggestion to "check for strange energy around the lights" is **not** present in either tool's output — it is the model connecting two pieces of retrieved evidence and adding a plausible-sounding inference/recommendation on top. This is model reasoning, not tool evidence — noted as the failure/limitation below.

## Failure / Limitation

**Unsupported inference layered on top of grounded evidence.** Neither tool ever said the flickering lights are "linked to the portal" or that there's "strange energy" to check for — the agent inferred this connection itself and presented it with the same confident tone as the grounded facts. A reader can't tell, from the final answer alone, which sentences are backed by tool output and which are the model's own embellishment. This is the core grounding risk in the lab: **the boundary between retrieved evidence and generated narrative is invisible in the final prose.**

A second, smaller limitation: `consult_demogorgon` uses `random.choice()` over 3 responses, so the exact same complaint can produce a different "grounded" answer on every run — the tool output is non-deterministic, which makes any single trace only representative of one possible run, not the tool's full behavior space.

## Mitigation (not implemented, noted for future work)

Separating tool-sourced sentences from model-generated inference in the output (e.g., via structured output with a `sources` field, or requiring inline citations per tool) would let a reviewer verify grounding without re-running the trace by hand.
