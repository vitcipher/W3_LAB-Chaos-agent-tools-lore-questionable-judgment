"""
Normal Objects - Creative Complaint Handler
An agent that fields absurd complaints about the Upside Down using
Stranger Things-themed tools. Built to trace one query -> tool evidence -> answer.
"""

import os
import random

from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.agents import create_agent
from langchain_core.tools import tool

load_dotenv()

if not os.environ.get("OPENAI_API_KEY"):
    raise RuntimeError("OPENAI_API_KEY not set. Copy .env.example to .env and fill it in.")


# ---------------------------------------------------------------------------
# Tools
# ---------------------------------------------------------------------------

@tool
def consult_demogorgon(complaint: str) -> str:
    """Consult the Demogorgon about a complaint involving the Upside Down.
    Use this when the complaint mentions monsters, the Upside Down, or things
    lurking in walls/closets. Returns one of three chaotic, unpredictable
    responses from the Demogorgon itself."""
    responses = [
        "The Demogorgon roars and knocks over your filing cabinet. Complaint acknowledged, apparently.",
        "The Demogorgon offers no words, only a low growl and a faint smell of rotten flowers. Interpret as you wish.",
        "The Demogorgon retreats into the wall, leaving behind a single petal-like spore. Consider the matter closed.",
    ]
    return random.choice(responses)


@tool
def check_hawkins_records(query: str) -> str:
    """Search the Hawkins National Laboratory records for a topic.
    Use this for factual lookups about portals, monsters, psychics, or
    electricity anomalies. Returns the matching record, or a not-found
    message if no topic matches the query."""
    records = {
        "portal": "Hawkins Lab File 77-B: A gate to the Upside Down was opened beneath the lab in 1983. Containment status: questionable.",
        "monsters": "Hawkins Lab File 81-D: Multiple entities cataloged, including the Demogorgon and Mind Flayer. Classification: extremely not normal.",
        "psychics": "Hawkins Lab File 11-A: Subject Eleven demonstrated telekinetic and psychic abilities under MKUltra-adjacent testing.",
        "electricity": "Hawkins Lab File 92-E: Localized power outages and flickering Christmas lights correlate with dimensional instability.",
    }
    query_lower = query.lower()
    for key, record in records.items():
        if key in query_lower:
            return record
    return "No matching Hawkins Lab record found for that query. File may be classified or simply doesn't exist."


@tool
def cast_interdimensional_spell(problem: str, creativity_level: str = "medium") -> str:
    """Cast a spell to interdimensionally resolve a problem.
    Use this when the complaint needs a creative or magical fix rather than
    a factual lookup. creativity_level can be "low", "medium", or "high" and
    controls how many spells are returned (1, 2, or 3 respectively)."""
    multiplier_map = {"low": 1, "medium": 2, "high": 3}
    multiplier = multiplier_map.get(creativity_level.lower(), 2)

    spells = [
        f"Spell of Sealing: seals '{problem}' behind a wall of Christmas lights.",
        f"Spell of Reversal: sends '{problem}' back through the gate it came from.",
        f"Spell of Distraction: lures '{problem}' away with a plate of Eggo waffles.",
        f"Spell of Binding: chains '{problem}' to the Hawkins Lab basement, indefinitely.",
    ]

    n = min(multiplier, len(spells))
    selected = random.sample(spells, n)
    return "\n".join(selected)


@tool
def gather_party_wisdom(question: str) -> str:
    """Ask the party (Mike, Dustin, Lucas, Will) for advice on a question.
    Use this for complaints that need common-sense, in-universe judgment
    rather than lab data or magic. Returns the matching party member's
    take, or a generic group huddle if no topic matches."""
    party_wisdom = {
        "mike": "Mike says: 'We don't leave anyone behind. Even a complaint this weird.'",
        "dustin": "Dustin says: 'Statistically speaking, this is a 10 out of 10 on the weirdness scale. I love it.'",
        "lucas": "Lucas says: 'Can we get some actual evidence before we panic about this?'",
        "will": "Will says: 'It felt like... something was watching. You should take this seriously.'",
    }
    question_lower = question.lower()
    for key, wisdom in party_wisdom.items():
        if key in question_lower:
            return wisdom
    return "The party huddles, argues for a bit, and agrees: 'We genuinely have no idea, but we'll figure it out.'"


TOOLS = [
    consult_demogorgon,
    check_hawkins_records,
    cast_interdimensional_spell,
    gather_party_wisdom,
]


# ---------------------------------------------------------------------------
# Agent
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """You are the Normal Objects Creative Complaint Handler, a support
agent for the Normal Objects universe (Stranger Things themed). Customers submit
strange, chaotic complaints and you resolve them by creatively using your tools.

You have four tools available: consult_demogorgon, check_hawkins_records,
cast_interdimensional_spell, and gather_party_wisdom. Use one or more of them,
in any order, to investigate and resolve each complaint. You may chain tools
if a complaint calls for it (e.g. look up a record, then cast a spell).

Always ground your final answer in what the tools actually returned -- quote
or clearly reference the tool output you relied on. Do not invent lore that
didn't come from a tool call. Keep the tone playful but the reasoning traceable.
"""

model = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)

agent = create_agent(
    model=model,
    tools=TOOLS,
    system_prompt=SYSTEM_PROMPT,
)


def run_complaint(complaint: str) -> dict:
    """Run one complaint through the agent and return the full message trace."""
    result = agent.invoke({"messages": [{"role": "user", "content": complaint}]})
    return result


def print_trace(result: dict) -> None:
    """Print every message in the run: user input, tool calls, tool outputs, final answer."""
    for msg in result["messages"]:
        msg_type = msg.__class__.__name__
        if msg_type == "AIMessage" and getattr(msg, "tool_calls", None):
            for tc in msg.tool_calls:
                print(f"[AGENT -> TOOL CALL] {tc['name']}({tc['args']})")
        elif msg_type == "ToolMessage":
            print(f"[TOOL OUTPUT: {msg.name}] {msg.content}")
        elif msg_type == "AIMessage":
            print(f"[AGENT FINAL ANSWER] {msg.content}")
        elif msg_type == "HumanMessage":
            print(f"[USER COMPLAINT] {msg.content}")
        print("-" * 60)


if __name__ == "__main__":
    sample_complaints = [
        "There's a portal to another dimension in my closet and my Christmas lights won't stop flickering. Please advise.",
        "My kid says a monster from the Upside Down ate his homework. Can someone look into this?",
        "I need this weird glowing spore removed from my garden immediately, get creative if you have to.",
    ]

    for complaint in sample_complaints:
        print("=" * 60)
        result = run_complaint(complaint)
        print_trace(result)
        print()
