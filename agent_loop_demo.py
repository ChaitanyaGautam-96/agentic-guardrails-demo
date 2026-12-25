"""
Production Agentic AI: Bounded State Machine + Tool Guardrails
Demonstrates why naive agent loops burn tokens vs. a bounded, schema-validated reflection loop.

Run:
  python agent_loop_demo.py
"""

import os
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


def mock_tool_sql_query(args: dict) -> tuple[bool, str]:
    """Simulated database tool that rejects unvalidated or unsafe queries."""
    query = args.get("sql", "")
    if not isinstance(query, str) or not query.strip():
        return False, "SchemaError: 'sql' must be a non-empty string"
    if "DROP " in query.upper() or "DELETE " in query.upper():
        return False, "SecurityError: Destructive SQL blocked by guardrail"
    if "LIMIT" not in query.upper():
        return False, "PolicyError: Missing LIMIT clause for safe read"
    return True, "OK: Returned 10 rows"


def run_naive_agent(max_sim_steps: int = 8) -> dict:
    """Naive while-loop agent: keeps retrying the same broken tool call without reflection."""
    calls, errors = 0, 0
    for _ in range(max_sim_steps):
        calls += 1
        ok, _ = mock_tool_sql_query({"sql": "SELECT * FROM users"})
        if not ok:
            errors += 1
    return {"calls": calls, "errors": errors, "status": "LOOP_TIMEOUT (Burned Budget)"}


def run_bounded_agent(max_steps: int = 4) -> dict:
    """Production agent: validates schema -> reflects on policy error -> succeeds cleanly."""
    calls, errors = 0, 0
    candidate_queries = [
        {"sql": "SELECT * FROM users"},             # Step 1: rejected (missing LIMIT)
        {"sql": "SELECT * FROM users LIMIT 10"},    # Step 2: self-corrected after reflection
    ]

    for step in range(max_steps):
        calls += 1
        args = candidate_queries[min(step, len(candidate_queries) - 1)]

        # Pre-execution guardrail check
        if "DROP " in args.get("sql", "").upper():
            errors += 1
            return {"calls": calls, "errors": errors, "status": "BLOCKED_BY_GUARDRAIL"}

        ok, msg = mock_tool_sql_query(args)
        if ok:
            return {"calls": calls, "errors": errors, "status": "SUCCESS (Self-Corrected)"}
        errors += 1  # Feed error back into agent reflection

    return {"calls": calls, "errors": errors, "status": "CIRCUIT_BREAKER_TRIPPED"}


def main():
    os.makedirs("results", exist_ok=True)
    naive = run_naive_agent()
    bounded = run_bounded_agent()
    print("Naive Agent:  ", naive)
    print("Bounded Agent:", bounded)

    # Visual Card for LinkedIn
    fig, ax = plt.subplots(figsize=(10.5, 6.2), facecolor="#0b1120")
    ax.set_facecolor("#0b1120")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    ax.text(50, 93.5, "Agentic AI in Production: Why Toy Loops Fail", color="#38bdf8",
            fontsize=19, fontweight="bold", ha="center")
    ax.text(50, 87.5, "Treat AI Agents like Distributed Systems: Add Schemas, Reflection & Circuit Breakers",
            color="#e2e8f0", fontsize=11, ha="center")

    # Left: Naive Agent
    b1 = FancyBboxPatch((3, 13), 44, 68, boxstyle="round,pad=1.2",
                        facecolor="#111827", edgecolor="#ef4444", linewidth=2)
    ax.add_patch(b1)
    ax.text(25, 75.5, "Naive Agent (while True)", color="#f87171", fontsize=13.5, fontweight="bold", ha="center")
    ax.text(25, 67, "1. LLM picks tool & guesses args", color="#cbd5e1", fontsize=10, ha="center")
    ax.text(25, 59, "2. Tool fails (missing LIMIT / bad JSON)", color="#cbd5e1", fontsize=10, ha="center")
    ax.text(25, 51, "3. Blindly retries the same call...", color="#fca5a5", fontsize=10, ha="center")
    ax.text(25, 36, f"{naive['calls']} Wasted Calls\n{naive['errors']} Errors · Budget Burned",
            color="#f87171", fontsize=13, fontweight="bold", ha="center", linespacing=1.4)
    ax.text(25, 20, "Result: Infinite Loop / High Token Bill", color="#94a3b8", fontsize=9.5, ha="center")

    # Right: Production Bounded Agent
    b2 = FancyBboxPatch((53, 13), 44, 68, boxstyle="round,pad=1.2",
                        facecolor="#111827", edgecolor="#34d399", linewidth=2)
    ax.add_patch(b2)
    ax.text(75, 75.5, "Bounded State-Machine Agent", color="#34d399", fontsize=13.5, fontweight="bold", ha="center")
    ax.text(75, 67, "1. Schema & Security Guardrail", color="#cbd5e1", fontsize=10, ha="center")
    ax.text(75, 59, "2. Reflection on exact Tool Error", color="#cbd5e1", fontsize=10, ha="center")
    ax.text(75, 51, "3. Hard Max-Step Circuit Breaker (4)", color="#a7f3d0", fontsize=10, ha="center")
    ax.text(75, 36, f"{bounded['calls']} Calls Total\nSelf-Corrected on Step 2!",
            color="#34d399", fontsize=13, fontweight="bold", ha="center", linespacing=1.4)
    ax.text(75, 20, "Result: Safe, Predictable, 75% Fewer Calls", color="#94a3b8", fontsize=9.5, ha="center")

    ax.text(50, 5, "Lesson: Reliable Agentic AI = 20% Prompting + 80% Backend Guardrails",
            color="#fbbf24", fontsize=11, fontweight="bold", ha="center")

    out_path = "results/agentic_guardrails_visual.png"
    plt.tight_layout()
    plt.savefig(out_path, dpi=180, facecolor="#0b1120")
    print(f"Saved {out_path}")


if __name__ == "__main__":
    main()
