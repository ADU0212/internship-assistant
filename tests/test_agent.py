import json

import pytest

from assistant.agent import MAX_STEPS, Agent
from assistant.demo import DemoLLM
from assistant.llm import LLMError

JOB = "We need Python, Docker and AWS. Good to have: Redis."


def call(*names):
    return {"role": "assistant", "content": None, "tool_calls": [
        {"id": name, "type": "function", "function": {"name": name, "arguments": "{}"}} for name in names]}


def answer(*skills):
    study = [{"skill": skill, "why": "Practise it"} for skill in skills]
    return {"role": "assistant", "content": json.dumps({"study": study})}


class ScriptedLLM:
    """Plays back fixed replies, so the tests need no internet and no key."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.seen = []

    def chat(self, messages, tools=None):
        self.seen = messages
        return self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]

    def ask_json(self, instructions, text):
        return {"required": ["Python", "Docker", "AWS"], "nice_to_have": ["Redis"]}


def test_agent_uses_the_tools_and_finishes():
    llm = ScriptedLLM(call("read_resume"), call("extract_job_skills"), call("compare_skills"),
                      answer("Docker", "AWS", "Redis"))
    result = Agent(llm).run(JOB)
    assert [step["tool"] for step in result["steps"]] == ["read_resume", "extract_job_skills", "compare_skills"]
    assert result["score"] == 33
    assert [topic["skill"] for topic in result["study"]] == ["Docker", "AWS", "Redis"]


def test_two_tools_in_one_step():
    llm = ScriptedLLM(call("read_resume", "extract_job_skills"), call("compare_skills"),
                      answer("Docker", "AWS", "Redis"))
    assert Agent(llm).run(JOB)["missing"] == ["Docker", "AWS"]


def test_wrong_order_is_reported_back_to_the_llm():
    llm = ScriptedLLM(call("compare_skills"), call("read_resume", "extract_job_skills"),
                      call("compare_skills"), answer("Docker", "AWS", "Redis"))
    result = Agent(llm).run(JOB)
    assert "error" in result["steps"][0]["result"]
    assert result["score"] == 33


def test_early_or_invented_answers_are_not_accepted():
    llm = ScriptedLLM(answer("Docker", "AWS", "Redis"), call("read_resume", "extract_job_skills"),
                      call("compare_skills"), answer("Docker", "Rust", "Go"), answer("Docker", "AWS", "Redis"))
    result = Agent(llm).run(JOB)
    assert "Rust" not in str(result["study"])
    assert sum("Not finished" in str(m.get("content")) for m in llm.seen) == 2


def test_agent_never_runs_forever():
    llm = ScriptedLLM(call("read_resume"))
    with pytest.raises(LLMError, match=str(MAX_STEPS)):
        Agent(llm).run(JOB)


def test_demo_mode_works_without_a_key():
    result = Agent(DemoLLM()).run(JOB)
    assert result["matched"] == ["Python"]
    assert len(result["study"]) == 3
