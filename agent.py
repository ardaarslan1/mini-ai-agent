"""
Mini AI Agent — ein werkzeugnutzender KI-Agent auf Basis der Anthropic-API.

Der Agent erhält eine Aufgabe in natürlicher Sprache, entscheidet selbst,
welche Werkzeuge (Tools) er aufruft, führt diese aus und nutzt die Ergebnisse,
um die Aufgabe zu lösen (Agenten-Loop mit Tool-Use).

Benutzung:
    export ANTHROPIC_API_KEY="dein-key"      # siehe .env.example
    python agent.py "Berechne 17 * 23 und schreibe das Ergebnis in result.txt"
"""

import os
import sys
import json

from anthropic import Anthropic
from tools import TOOL_SCHEMAS, execute_tool

MODEL = os.environ.get("AGENT_MODEL", "claude-sonnet-4-5")
MAX_STEPS = 10

SYSTEM_PROMPT = (
    "Du bist ein hilfreicher Agent, der Aufgaben Schritt für Schritt loest. "
    "Nutze die bereitgestellten Werkzeuge, wenn sie helfen. "
    "Wenn die Aufgabe geloest ist, antworte mit einer kurzen Zusammenfassung."
)


def run_agent(task: str, max_steps: int = MAX_STEPS) -> str:
    client = Anthropic()  # liest ANTHROPIC_API_KEY aus der Umgebung
    messages = [{"role": "user", "content": task}]

    for step in range(1, max_steps + 1):
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=TOOL_SCHEMAS,
            messages=messages,
        )

        # Textausgaben des Modells anzeigen
        for block in response.content:
            if block.type == "text" and block.text.strip():
                print(f"[Agent] {block.text.strip()}")

        if response.stop_reason != "tool_use":
            # Keine weiteren Tool-Aufrufe -> fertig
            final = "".join(b.text for b in response.content if b.type == "text")
            return final.strip()

        # Assistant-Nachricht (inkl. tool_use-Bloecke) in den Verlauf aufnehmen
        messages.append({"role": "assistant", "content": response.content})

        # Jeden Tool-Aufruf ausfuehren und Ergebnis zurueckgeben
        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                print(f"[Tool ] {block.name}({json.dumps(block.input, ensure_ascii=False)})")
                result = execute_tool(block.name, block.input)
                print(f"[Erg. ] {result}")
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": str(result),
                })
        messages.append({"role": "user", "content": tool_results})

    return "Maximale Schrittzahl erreicht, ohne die Aufgabe abzuschliessen."


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print('Benutzung: python agent.py "<Aufgabe>"')
        sys.exit(1)
    task = " ".join(sys.argv[1:])
    print(f"[Task ] {task}\n")
    answer = run_agent(task)
    print(f"\n[Fertig] {answer}")
