# Mini AI Agent

Ein kompakter, **werkzeugnutzender KI-Agent** in Python auf Basis der
[Anthropic-API](https://docs.anthropic.com/). Der Agent erhält eine Aufgabe in
natürlicher Sprache, entscheidet selbst, welche **Tools** er aufruft, führt diese
aus und nutzt die Ergebnisse, um die Aufgabe zu lösen – ein einfacher
**Agenten-Loop** mit Tool-Use (Function Calling).

## Features

- **Agenten-Loop** mit mehreren Schritten (Modell ↔ Tool-Ausführung ↔ Modell)
- **Tool-Use** über die Anthropic Messages API (`tools` + `tool_result`)
- Vier Beispiel-Tools: `calculator`, `read_file`, `write_file`, `list_files`
- **Sandbox** für Datei-Tools (kein Zugriff außerhalb des Arbeitsverzeichnisses)
- Leicht erweiterbar: neues Tool = ein Schema + eine Funktion in `tools.py`

## Architektur

```
agent.py   ── Agenten-Loop: Aufgabe -> Modell -> Tool-Aufrufe -> Ergebnis
tools.py   ── Tool-Schemas (für die API) + Ausführung (execute_tool)
workspace/ ── Sandbox-Verzeichnis für die Datei-Tools (wird automatisch angelegt)
```

Ablauf pro Schritt:
1. Der Agent schickt den Gesprächsverlauf + Tool-Definitionen an das Modell.
2. Fordert das Modell einen Tool-Aufruf an (`stop_reason == "tool_use"`), wird das
   Tool ausgeführt und das Ergebnis als `tool_result` zurückgegeben.
3. Sonst ist die Aufgabe gelöst und die finale Antwort wird ausgegeben.

## Installation

```bash
pip install -r requirements.txt
cp .env.example .env          # und den API-Key eintragen
export ANTHROPIC_API_KEY="dein-key"
```

## Benutzung

```bash
python agent.py "Berechne 17 * 23 und schreibe das Ergebnis in result.txt"
python agent.py "Lege eine Datei notizen.txt mit einer Einkaufsliste an und liste danach alle Dateien auf"
```

## Eigenes Tool hinzufügen

1. Funktion in `tools.py` schreiben (z. B. `tool_http_get`).
2. Schema zu `TOOL_SCHEMAS` und Eintrag zu `_DISPATCH` ergänzen.
3. Fertig – der Agent kann das Tool ab sofort nutzen.

## Konfiguration

| Variable            | Standard             | Beschreibung                        |
|---------------------|----------------------|-------------------------------------|
| `ANTHROPIC_API_KEY` | –                    | API-Key (erforderlich)              |
| `AGENT_MODEL`       | `claude-sonnet-4-5`  | verwendetes Modell                  |
| `AGENT_WORKDIR`     | `./workspace`        | Sandbox für Datei-Tools             |

## Lizenz

MIT
