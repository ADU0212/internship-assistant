from assistant.tools import compare_skills, extract_job_skills, is_in_text, normalise, read_resume


class FakeLLM:
    def __init__(self, reply):
        self.reply = reply

    def ask_json(self, instructions, text):
        return self.reply


def test_resume_has_skills_and_projects():
    resume = read_resume()
    assert "Python" in resume["skills"]
    assert resume["projects"]


def test_different_spellings_are_the_same_skill():
    assert normalise("React.js") == normalise(" react ")
    assert normalise("Postgres") == normalise("PostgreSQL")


def test_java_is_not_found_inside_javascript():
    assert not is_in_text("Java", "We use JavaScript")
    assert not is_in_text("C", "We use C++ and C#")
    assert is_in_text("C++", "We use C++, Python")


def test_another_name_for_a_skill_is_found():
    assert is_in_text("React", "Experience with ReactJS")


def test_skills_that_are_not_in_the_text_are_removed():
    llm = FakeLLM({"required": ["Python", "Rust", "python"], "nice_to_have": ["Docker", "Python"]})
    result = extract_job_skills("We need Python. Docker is a plus.", llm)
    assert result == {"required": ["Python"], "nice_to_have": ["Docker"]}


def test_score_uses_only_required_skills():
    job = {"required": ["Python", "React.js", "Docker", "AWS"], "nice_to_have": ["SQL", "Redis"]}
    result = compare_skills(["Python", "React", "SQL"], job)
    assert result["matched"] == ["Python", "React.js"]
    assert result["missing"] == ["Docker", "AWS"]
    assert result["optional_matched"] == ["SQL"]
    assert result["score"] == 50


def test_no_required_skills_gives_no_score():
    assert compare_skills(["Python"], {"required": [], "nice_to_have": []})["score"] is None
