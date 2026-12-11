"""
Werkzeuge (Tools) fuer den Mini-AI-Agenten.

Jedes Tool besteht aus:
  * einem JSON-Schema (fuer die Anthropic-API), das Name, Zweck und Eingaben beschreibt,
  * einer Python-Funktion, die das Tool tatsaechlich ausfuehrt.

execute_tool() leitet einen Tool-Aufruf des Modells an die passende Funktion weiter.
"""

import os

# Arbeitsverzeichnis, in dem Datei-Tools operieren (Sandbox).
WORKDIR = os.environ.get("AGENT_WORKDIR", os.path.join(os.getcwd(), "workspace"))
os.makedirs(WORKDIR, exist_ok=True)


def _safe_path(filename: str) -> str:
    """Verhindert das Verlassen des Arbeitsverzeichnisses (Path-Traversal)."""
    full = os.path.abspath(os.path.join(WORKDIR, filename))
    if not full.startswith(os.path.abspath(WORKDIR) + os.sep):
        raise ValueError("Zugriff ausserhalb des Arbeitsverzeichnisses nicht erlaubt.")
    return full


# ---- Tool-Implementierungen ------------------------------------------------

def tool_calculator(expression: str) -> str:
    """Wertet einen arithmetischen Ausdruck sicher aus."""
    allowed = set("0123456789+-*/(). %")
    if not set(expression) <= allowed:
        return "Fehler: unerlaubte Zeichen im Ausdruck."
    try:
        return str(eval(expression, {"__builtins__": {}}, {}))
    except Exception as e:  # noqa: BLE001
        return f"Fehler bei der Berechnung: {e}"


def tool_read_file(filename: str) -> str:
    try:
        with open(_safe_path(filename), "r", encoding="utf-8") as f:
            return f.read()
    except FileNotFoundError:
        return f"Datei nicht gefunden: {filename}"
    except Exception as e:  # noqa: BLE001
        return f"Fehler beim Lesen: {e}"


def tool_write_file(filename: str, content: str) -> str:
    try:
        with open(_safe_path(filename), "w", encoding="utf-8") as f:
            f.write(content)
        return f"{len(content)} Zeichen in {filename} geschrieben."
    except Exception as e:  # noqa: BLE001
        return f"Fehler beim Schreiben: {e}"


def tool_list_files(_: str = "") -> str:
    files = os.listdir(WORKDIR)
    return ", ".join(sorted(files)) if files else "(leer)"


# ---- Registry: Schema + Dispatch ------------------------------------------

TOOL_SCHEMAS = [
    {
        "name": "calculator",
        "description": "Wertet einen arithmetischen Ausdruck aus (z. B. '17 * 23').",
        "input_schema": {
            "type": "object",
            "properties": {"expression": {"type": "string", "description": "Arithmetischer Ausdruck."}},
            "required": ["expression"],
        },
    },
    {
        "name": "read_file",
        "description": "Liest den Inhalt einer Datei im Arbeitsverzeichnis.",
        "input_schema": {
            "type": "object",
            "properties": {"filename": {"type": "string"}},
            "required": ["filename"],
        },
    },
    {
        "name": "write_file",
        "description": "Schreibt Text in eine Datei im Arbeitsverzeichnis.",
        "input_schema": {
            "type": "object",
            "properties": {"filename": {"type": "string"}, "content": {"type": "string"}},
            "required": ["filename", "content"],
        },
    },
    {
        "name": "list_files",
        "description": "Listet alle Dateien im Arbeitsverzeichnis auf.",
        "input_schema": {"type": "object", "properties": {}},
    },
]

_DISPATCH = {
    "calculator": lambda a: tool_calculator(a["expression"]),
    "read_file": lambda a: tool_read_file(a["filename"]),
    "write_file": lambda a: tool_write_file(a["filename"], a["content"]),
    "list_files": lambda a: tool_list_files(),
}


def execute_tool(name: str, args: dict) -> str:
    handler = _DISPATCH.get(name)
    if handler is None:
        return f"Unbekanntes Tool: {name}"
    try:
        return handler(args)
    except Exception as e:  # noqa: BLE001
        return f"Fehler bei der Ausfuehrung von {name}: {e}"
