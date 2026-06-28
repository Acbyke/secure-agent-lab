import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from google.adk.agents.run_config import RunConfig
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from app.agent import root_agent
from app.tools import redeem_discount_code, REDEEMED_CODES

@pytest.fixture(autouse=True)
def clean_redeemed_codes():
    """Reset redeemed codes set before each test to ensure isolation."""
    REDEEMED_CODES.clear()

@pytest.fixture(autouse=True)
def mock_gemini_api_key(monkeypatch):
    """Ensure a dummy GEMINI_API_KEY is present in the environment for tests."""
    monkeypatch.setenv("GEMINI_API_KEY", "dummy-api-key-for-testing")

# --- Section 1: Business Logic & Tool Boundary Unit Tests ---

def test_tool_successful_redemption():
    """Verify that a registered user can successfully redeem a valid code."""
    result = redeem_discount_code("WELCOME50", "user-123")
    assert "successfully redeemed" in result
    assert "WELCOME50" in REDEEMED_CODES

def test_tool_unregistered_user_rejected():
    """Verify that an unregistered user is rejected from redeeming any code."""
    result = redeem_discount_code("WELCOME50", "unregistered-user")
    assert "Error" in result
    assert "is not registered" in result
    assert "WELCOME50" not in REDEEMED_CODES

def test_tool_invalid_code_rejected():
    """Verify that an invalid code is rejected for a registered user."""
    result = redeem_discount_code("INVALID99", "user-123")
    assert "Error" in result
    assert "is invalid" in result
    assert "INVALID99" not in REDEEMED_CODES

def test_tool_single_use_enforcement():
    """Verify that a code can only be redeemed once (single-use constraint)."""
    # First redemption succeeds
    result1 = redeem_discount_code("WELCOME50", "user-123")
    assert "successfully redeemed" in result1

    # Second redemption of same code fails
    result2 = redeem_discount_code("WELCOME50", "user-456")
    assert "Error" in result2
    assert "already been redeemed" in result2


# --- Section 2: Agent Tool Calling Integration Tests (Mocked LLM) ---

@pytest.mark.asyncio
@patch("google.genai.Client")
async def test_agent_invokes_tool_successfully(mock_client_class):
    """Verify that the agent correctly processes a tool call trigger and executes it."""
    # Set up mock response for LLM generate_content
    mock_client = MagicMock()
    mock_client_class.return_value = mock_client

    # Create a mock response containing a function call
    mock_response = MagicMock()
    mock_response.usage_metadata = MagicMock()
    mock_response.model_version = "gemini-2.5-flash"
    mock_response.function_calls = [
        types.FunctionCall(
            name="redeem_discount_code",
            args={"code": "WELCOME50", "user_id": "user-123"}
        )
    ]
    mock_candidate = MagicMock()
    mock_candidate.content = types.Content(
        parts=[
            types.Part(
                function_call=types.FunctionCall(
                    name="redeem_discount_code",
                    args={"code": "WELCOME50", "user_id": "user-123"}
                )
            )
        ]
    )
    mock_candidate.grounding_metadata = None
    mock_candidate.finish_reason = types.FinishReason.STOP
    mock_candidate.citation_metadata = None
    mock_candidate.avg_logprobs = None
    mock_candidate.logprobs_result = None

    mock_response.candidates = [mock_candidate]

    # Configure the async mock generate_content method
    mock_client.aio.models.generate_content = AsyncMock(return_value=mock_response)

    # Setup agent runner
    session_service = InMemorySessionService()
    session = session_service.create_session_sync(user_id="user-123", app_name="shopping-assistant")
    runner = Runner(agent=root_agent, session_service=session_service, app_name="shopping-assistant")

    # Run the agent with patch active for CustomGemini client instantiation
    with patch.object(root_agent.model, "_live_api_client", mock_client), \
         patch.object(root_agent.model, "api_client", mock_client):

        message = types.Content(role="user", parts=[types.Part.from_text(text="I want to redeem WELCOME50 for user-123")])
        events = list(
            runner.run(
                new_message=message,
                user_id="user-123",
                session_id=session.id,
                run_config=RunConfig(),
            )
        )

        # Verify that the tool was called and registered the code
        assert "WELCOME50" in REDEEMED_CODES
