from doom_ai.agents import AGENTS, select_agent

def test_catalogue_has_18_unique_agents():
    ids=[a.id for a in AGENTS]
    assert len(ids)==18
    assert len(ids)==len(set(ids))

def test_code_request_routes_to_engineer():
    assert select_agent("Python 코드 개발").id=="engineer"

def test_explicit_selection():
    assert select_agent("hello","scientist").id=="scientist"

def test_unknown_agent_rejected():
    try:
        select_agent("hello","not-real")
    except ValueError:
        return
    raise AssertionError("Unknown agent must be rejected")
