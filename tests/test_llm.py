import json

import httpx
import pytest

from assistant.llm import LLM, LLMError, parse_json


def make_llm(handler):
    return LLM("test-key", "https://example.test/v1", "test-model", httpx.MockTransport(handler))


def test_request_is_sent_in_the_right_format():
    def handler(request):
        body = json.loads(request.content)
        assert str(request.url) == "https://example.test/v1/chat/completions"
        assert request.headers["authorization"] == "Bearer test-key"
        assert body["model"] == "test-model" and body["tools"] == ["a tool"]
        return httpx.Response(200, json={"choices": [{"message": {"role": "assistant", "content": "hi"}}]})

    assert make_llm(handler).chat([{"role": "user", "content": "hello"}], ["a tool"])["content"] == "hi"


@pytest.mark.parametrize("code, reason", [(401, "key is wrong"), (429, "usage limit"), (500, "try again")])
def test_api_errors_have_clear_messages(code, reason):
    with pytest.raises(LLMError, match=reason):
        make_llm(lambda request: httpx.Response(code)).chat([])


def test_no_internet():
    def handler(request):
        raise httpx.ConnectError("offline")

    with pytest.raises(LLMError, match="internet"):
        make_llm(handler).chat([])


def test_unexpected_reply():
    with pytest.raises(LLMError, match="unexpected"):
        make_llm(lambda request: httpx.Response(200, json={"choices": []})).chat([])


def test_json_with_and_without_a_fence():
    assert parse_json('{"a": 1}') == {"a": 1}
    assert parse_json('```json\n{"a": 1}\n```') == {"a": 1}
    for bad in ("not json", "[1, 2]", None):
        with pytest.raises(LLMError):
            parse_json(bad)
