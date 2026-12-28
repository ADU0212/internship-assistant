"""Demo mode: lets anyone try the project without an API key.

No AI model is used here. Fixed rules take the place of the LLM, so the result
is simpler. The tools and the agent loop are the same as in the real mode.
"""

import json
import re

from assistant.tools import is_in_text

KNOWN_SKILLS = [
    "Python", "Java", "JavaScript", "TypeScript", "SQL", "C++", "HTML", "CSS",
    "React", "Node.js", "Django", "Flask", "FastAPI", "REST API", "REST APIs",
    "PostgreSQL", "MySQL", "MongoDB", "Redis", "Docker", "Kubernetes", "AWS", "GCP",
    "Machine Learning", "Deep Learning", "NLP", "LLM", "RAG", "LangChain",
    "scikit-learn", "PyTorch", "TensorFlow", "Pandas", "NumPy", "OpenCV", "Git",
]
OPTIONAL_WORDS = ("good to have", "nice to have", "a plus", "optional", "bonus")


class DemoLLM:
    """Has the same two methods as the real LLM class."""

    def chat(self, messages, tools=None):
        done = [m for m in messages if m["role"] == "tool"]
        order = ["read_resume", "extract_job_skills", "compare_skills"]
        if len(done) < len(order):
            name = order[len(done)]
            return {"role": "assistant", "content": None, "tool_calls": [
                {"id": f"demo-{name}", "type": "function",
                 "function": {"name": name, "arguments": "{}"}}]}
        result = json.loads(done[-1]["content"])
        skills = (result["missing"] + result["optional_missing"]
                  + result["matched"] + result["optional_matched"])
        study = [{"skill": s, "why": f"Learn the basics of {s} and practise explaining one example."}
                 for s in skills[:3]]
        return {"role": "assistant", "content": json.dumps({"study": study})}

    def ask_json(self, instructions, text):
        required, optional = [], []
        optional_section = False
        for line in text.splitlines():
            heading = line.strip().lower().rstrip(":")
            if heading in OPTIONAL_WORDS:
                optional_section = True
            elif line.strip().endswith(":"):
                optional_section = False
            for sentence in re.split(r"(?<=[.;])\s+", line):
                is_optional = optional_section or any(w in sentence.lower() for w in OPTIONAL_WORDS)
                for skill in KNOWN_SKILLS:
                    if is_in_text(skill, sentence):
                        (optional if is_optional else required).append(skill)
        return {"required": required, "nice_to_have": optional}
