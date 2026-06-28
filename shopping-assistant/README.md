# Shopping Assistant ReAct Agent

A secure, autonomous ReAct agent designed to act as a shopping assistant. This project demonstrates advanced agent orchestration using the **Google Agent Development Kit (ADK)**, coupled with secure paved roads, custom hook validation, and pre-commit security gates.

---

## 🚀 Key Features & Capabilities

### 1. Business Logic: Single-Use Discount Redemption
The agent registers a custom python tool `redeem_discount_code` defined in [app/tools.py](file:///C:/Users/Omistaja/secure-agent-lab/shopping-assistant/app/tools.py):
*   **Targeted Validation**: Restricts coupon redemption to a set of registered user IDs (`user-123`, `user-456`, `user-789`, `customer-1`).
*   **Single-Use Enforcement**: Remembers redeemed codes in an in-memory set and rejects subsequent redemption requests for the same code.

### 2. Custom Security Controls (Paved Roads)

*   **TDD Planning Gate**: Enforces structured implementation phases. Every development cycle requires an implementation plan mapping security boundaries and regression assertions (defined in [.agents/CONTEXT.md](file:///C:/Users/Omistaja/secure-agent-lab/shopping-assistant/.agents/CONTEXT.md)).
*   **Shell Command Validation Hook**: A `PreToolUse` hook ([.agents/hooks.json](file:///C:/Users/Omistaja/secure-agent-lab/shopping-assistant/.agents/hooks.json)) intercepts system tool execution calls and delegates them to [.agents/scripts/validate_tool_call.py](file:///C:/Users/Omistaja/secure-agent-lab/shopping-assistant/.agents/scripts/validate_tool_call.py) to block destructive patterns like `rm -rf`.
*   **Pre-Commit Secrets Scanning**: Integrates a native pre-commit scan ([.pre-commit-config.yaml](file:///C:/Users/Omistaja/secure-agent-lab/shopping-assistant/.pre-commit-config.yaml)) powered by a local rules scanner ([.semgrep/rules.yaml](file:///C:/Users/Omistaja/secure-agent-lab/shopping-assistant/.semgrep/rules.yaml)) to block commits containing hardcoded Google/Gemini API keys.

---

## 📂 Project Structure

```
shopping-assistant/
├── .agents/
│   ├── CONTEXT.md                  # Development context and TDD planning guidelines
│   ├── hooks.json                  # PreToolUse command intercept configurations
│   └── scripts/
│       ├── validate_tool_call.py   # Shell command safety inspection script
│       └── semgrep_shim.py         # Native Windows/Unix secrets scanner shim
├── .semgrep/
│   └── rules.yaml                  # Custom Regex security rules for secret scanning
├── app/
│   ├── agent.py                    # CustomGemini client loading configuration
│   ├── tools.py                    # Discount redemption business logic
│   └── fast_api_app.py             # Local development server endpoints
├── tests/
│   ├── test_agent.py               # Mocked security and business logic test suite
│   └── unit/
│       └── test_discount_tool.py   # Tool-level unit tests
├── threat_model.md                 # STRIDE threat modeling assessment report
├── .pre-commit-config.yaml         # Formatting and security scan git hook settings
└── pyproject.toml                  # Project packaging and dependency rules
```

---

## 🛠️ Getting Started

### 1. Requirements
*   **uv**: Fast Python packaging manager - [Install uv](https://docs.astral.sh/uv/getting-started/installation/)
*   **agents-cli**: Google Agent CLI - Install with `uv tool install google-agents-cli`

### 2. Install Dependencies
Run `uv sync` from the `shopping-assistant` directory to set up the virtualenv:
```bash
uv sync
```

### 3. Configure API Key
The agent retrieves its key dynamically from the environment. Export your key before running:
```bash
export GEMINI_API_KEY="your-api-key-here"
export GOOGLE_GENAI_USE_ENTERPRISE=FALSE
```

---

## 🧪 Testing & Execution

### Run the Test Suite
The integration and unit tests cover validation, registration verification, single-use check constraints, and mock agent response tests:
```bash
uv run pytest tests/test_agent.py
```

### Run the Local Playground
Interact with the agent directly in your browser:
```bash
agents-cli playground
```

### Try Staging and Committing Changes
The pre-commit hooks will automatically sanitize formatting and verify no hardcoded secrets exist:
```bash
git add .
uv run git commit -m "your commit message"
```
