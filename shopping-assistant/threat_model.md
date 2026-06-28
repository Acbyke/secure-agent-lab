# STRIDE Threat Model Assessment: Shopping Assistant Agent

This document presents a systematic threat model for the `shopping-assistant` agent application based on the STRIDE methodology.

---

## 1. System boundaries & Data Flow

```mermaid
graph TD
    User([Customer / Client]) -->|REST/API Requests| FastAPI[FastAPI Serving Layer]
    FastAPI -->|Orchestration| ADKApp[ADK App / root_agent]
    ADKApp -->|Gemini API Calls| Gemini[Gemini 2.5 Flash Model]
    ADKApp -->|Tool Execution| DiscountTool[redeem_discount_code Tool]
    DiscountTool -->|Reads/Writes| InMemoryStore[(In-Memory Python Sets)]
```

### System Boundaries
*   **External Boundary**: Client requests entering `app/fast_api_app.py`.
*   **Agent/Model Boundary**: Structured tool calls and prompt responses between the ADK orchestrator and the Gemini API.
*   **Storage Boundary**: Interactions with the module-level state (`REDEEMED_CODES`, `REGISTERED_USERS`) in `app/tools.py`.

---

## 2. STRIDE Assessment

| Threat Category | Identified Threat | Severity | Mitigation Strategy |
| :--- | :--- | :--- | :--- |
| **S**poofing | **User Identity Spoofing**: Users can input any `user_id` (e.g. `user-123`) to redeem codes. The tool only checks if the string is in `REGISTERED_USERS` with no authentication check. | **High** | Authenticate users using JWT or OAuth 2.0 at the API boundary and pass the verified identity securely to the tool context. |
| **T**ampering | **In-Memory Store Reset**: Redeemed codes (`REDEEMED_CODES`) are tracked in an ephemeral in-memory set. Process restarts or server redeployments clear the set, letting users reuse codes. | **High** | Replace the in-memory set with a persistent database store (e.g., Firestore or Cloud SQL) supporting atomic transactional updates. |
| **R**epudiation | **Lack of Audit Logging**: Redemptions are returned as strings to the user, but there is no tamper-evident audit logging for security compliance. | **Medium** | Implement structured logging of all redemptions (including timestamp, user_id, coupon code, and outcome) to a secure service like Google Cloud Logging. |
| **I**nformation Disclosure | **Hardcoded API Key**: The Gemini model initialization in `app/agent.py` contains a hardcoded mock API key (`AIzaSyD-mock-key-value-12345`), risking leak of credentials. | **High** | Remove the hardcoded API key. Load it from environment variables or fetch it securely from Google Cloud Secret Manager. |
| **D**enial of Service | **API Quota & Resource Exhaustion**: There are no rate limits on the endpoints. Users can spam requests to trigger expensive model calls or overwhelm the server. | **Medium** | Implement rate limiting (e.g., using `slowapi` or API Gateway) and set timeouts on model and tool calls. |
| **E**levation of Privilege | **Unauthorized Tool Access**: Any user interacting with the agent can command it to run the discount redemption tool, bypass user roles. | **Medium** | Implement Role-Based Access Control (RBAC) to ensure only authorized users or customer accounts can invoke privilege-sensitive tools. |

---

## 3. Security Recommendations

1.  **Remove Hardcoded Secrets**: Swap `api_key="AIzaSyD-mock-key-value-12345"` in `app/agent.py` with standard environment checks (`os.environ["GEMINI_API_KEY"]`).
2.  **Move to Persistent DB**: Replace module-level Python sets with a transactional database to guarantee single-use enforcement even across server restarts.
3.  **Validate User Identities**: Introduce proper token-based authentication to verify that the person requesting redemption actually owns the `user_id` being passed.
