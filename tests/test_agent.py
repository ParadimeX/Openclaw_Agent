from agent import Agent


def test_basic_memory_and_response():
    a = Agent()
    out1 = a.run_turn("hello")
    assert "ok: hello" in out1
    assert len(a.memory) >= 2


def test_tool_time():
    a = Agent()
    out = a.run_turn("/time")
    assert out.startswith("time: ")
