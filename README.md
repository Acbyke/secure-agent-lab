# Secure Agent Lab

A repository dedicated to developing, testing, and hardening secure agentic workflows and paved roads.

This lab focuses on implementing robust security boundaries, threat-modeling assessments, and regression test suites for LLM-powered applications.

---

## 📂 Active Projects

### 🛍️ [Shopping Assistant](./shopping-assistant)
An autonomous ReAct agent built with the **Google Agent Development Kit (ADK)**. It implements custom security controls to prevent credential leaks and protect against malicious actions.

*   **Paved Roads & Guardrails**:
    *   **TDD Planning Gate**: Architectural planning guidelines enforcing security assertions before implementation (see [shopping-assistant/.agents/CONTEXT.md](./shopping-assistant/.agents/CONTEXT.md)).
    *   **Tool Execution Hook**: A `PreToolUse` shell interceptor that blocks destructive commands (like `rm -rf`).
    *   **Pre-Commit Scan**: A native local scanning framework that catches hardcoded secret keys before they can be committed to Git.
*   **Security Threat Assessment**: Structured STRIDE assessment detailing potential spoofing, tampering, and information disclosure vectors (see [shopping-assistant/threat_model.md](./shopping-assistant/threat_model.md)).

---

## 🚀 Getting Started

To explore the shopping assistant project, navigate into the project directory:

```bash
cd shopping-assistant
```

Refer to the [Shopping Assistant README](./shopping-assistant/README.md) for full details on installing dependencies (`uv sync`), running the test suite (`pytest`), and launching the agent playground environment.
