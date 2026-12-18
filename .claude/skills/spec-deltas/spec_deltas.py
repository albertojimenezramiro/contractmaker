"""Show what the delta specs of an OpenSpec change do to the main specs, scenario by scenario.

The facts come from the OpenSpec CLI: the change and the main specs are read with
`openspec show --json`, so this script never parses Markdown on its own. It prints Markdown
for the conversation: one line per capability with changes and, for each modified
capability, one block per requirement with changes. Changed lines go in `diff` blocks, with
the changed words between ⟦ and ⟧. Each scenario goes in a quote, under its requirement.

Usage: python3 spec_deltas.py <change> [--store <id>]
"""

import difflib
import json
import re
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

MARK_OPEN = "⟦"
MARK_CLOSE = "⟧"
# Below this similarity two lines are shown as different, with no words marked.
MIN_MARK_RATIO = 0.4
# From this similarity a removed and an added scenario are taken as one renamed scenario.
MIN_RENAME_RATIO = 0.6
SENTENCE_END = re.compile(r"(?<=[.!?])\s+(?=[A-ZÁÉÍÓÚÑ¿¡«(`*])")
STEP_MARKUP = re.compile(r"^-\s*\*\*(\w+)\*\*")


@dataclass
class Scenario:
    name: str
    steps: list[str]


@dataclass
class Requirement:
    name: str
    sentences: list[str]
    scenarios: list[Scenario]


def run_openspec(args: list[str], store: str | None) -> dict:
    """Run an OpenSpec command with --json and return its parsed output."""
    command = ["openspec", *args, "--json"]
    if store:
        command += ["--store", store]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    if result.returncode != 0:
        sys.exit(f"openspec {' '.join(args)} failed:\n{result.stderr or result.stdout}")
    return json.loads(result.stdout)


def sentences_of(text: str) -> list[str]:
    """Split a requirement description into sentences, ignoring the hard line wraps."""
    joined = " ".join(line.strip() for line in text.splitlines() if line.strip())
    return [sentence for sentence in SENTENCE_END.split(joined) if sentence]


def steps_of(raw_text: str) -> list[str]:
    """Turn the lines of a scenario into steps like "GIVEN que …", joining wrapped lines."""
    steps: list[str] = []
    for line in raw_text.splitlines():
        stripped = line.strip()
        if not stripped:
            continue
        if stripped.startswith("-") or not steps:
            steps.append(STEP_MARKUP.sub(r"\1", stripped).lstrip("- ").strip())
        else:
            steps[-1] += " " + stripped
    return steps


def requirement_of(data: dict) -> Requirement:
    return Requirement(
        name=data["name"],
        sentences=sentences_of(data.get("text", "")),
        scenarios=[Scenario(s["name"], steps_of(s.get("rawText", ""))) for s in data.get("scenarios", [])],
    )


def similarity(old: str, new: str) -> float:
    return difflib.SequenceMatcher(None, old, new).ratio()


def mark_words(old: str, new: str) -> tuple[str, str]:
    """Wrap each run of words that differs between two lines in ⟦ ⟧, on each side."""
    old_words = old.split()
    new_words = new.split()
    old_out: list[str] = []
    new_out: list[str] = []
    matcher = difflib.SequenceMatcher(None, old_words, new_words, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            old_out += old_words[i1:i2]
            new_out += new_words[j1:j2]
            continue
        if i2 > i1:
            old_out.append(MARK_OPEN + " ".join(old_words[i1:i2]) + MARK_CLOSE)
        if j2 > j1:
            new_out.append(MARK_OPEN + " ".join(new_words[j1:j2]) + MARK_CLOSE)
    return " ".join(old_out), " ".join(new_out)


def keyword(line: str) -> str:
    """The step keyword of a scenario line (GIVEN, WHEN, THEN, AND), or "" for a sentence."""
    first = line.split(maxsplit=1)[0] if line.strip() else ""
    return first if first.isupper() and first.isalpha() else ""


def pair_lines(removed: list[str], added: list[str]) -> list[tuple[int, int]]:
    """Pair each removed line with the most similar added line, keeping their order.

    Scenario steps only pair with steps of the same keyword, so a new GIVEN does not push
    the old WHEN against the new GIVEN.
    """
    pairs: list[tuple[int, int]] = []
    next_added = 0
    for i, old in enumerate(removed):
        candidates = [j for j in range(next_added, len(added)) if keyword(added[j]) == keyword(old)]
        if not candidates:
            continue
        best = max(candidates, key=lambda j: similarity(old, added[j]))
        if similarity(old, added[best]) >= MIN_MARK_RATIO:
            pairs.append((i, best))
            next_added = best + 1
    return pairs


def diff_lines(old: list[str], new: list[str]) -> list[str]:
    """Lines for a diff block: unchanged lines with two spaces, removed with "- ", added with "+ "."""
    out: list[str] = []
    matcher = difflib.SequenceMatcher(None, old, new, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            out += [f"  {line}" for line in old[i1:i2]]
            continue
        removed = old[i1:i2]
        added = new[j1:j2]
        for i, j in pair_lines(removed, added):
            removed[i], added[j] = mark_words(removed[i], added[j])
        out += [f"- {line}" for line in removed]
        out += [f"+ {line}" for line in added]
    return out


def diff_block(lines: list[str]) -> str:
    return "```diff\n" + "\n".join(lines) + "\n```"


def quote(text: str) -> str:
    """Put a block of Markdown in a quote, so that it hangs from the requirement above it."""
    return "\n".join(f"> {line}" if line else ">" for line in text.splitlines())


def scenario_block(title: str, lines: list[str] | None = None) -> str:
    """A scenario in a quote: its title and, if there are lines, its diff block."""
    return quote(title if lines is None else f"{title}\n\n{diff_block(lines)}")


def line_numbers(path: Path) -> tuple[dict[str, int], dict[tuple[str, str], int]]:
    """Line of each requirement and of each scenario within its requirement, in a delta spec.

    A requirement that is only renamed has no heading of its own: its line is the one of its TO.
    """
    requirements: dict[str, int] = {}
    scenarios: dict[tuple[str, str], int] = {}
    current = ""
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if match := re.match(r"^###\s+Requirement:\s*(.+?)\s*$", line):
            current = match.group(1)
            requirements.setdefault(current, number)
        elif match := re.match(r"^\s*-\s*TO:\s*`?###\s+Requirement:\s*(.+?)`?\s*$", line):
            requirements.setdefault(match.group(1), number)
        elif match := re.match(r"^####\s+Scenario:\s*(.+?)\s*$", line):
            scenarios.setdefault((current, match.group(1)), number)
    return requirements, scenarios


class CapabilityReport:
    def __init__(self, delta_path: Path, shown_path: str, main: dict[str, Requirement]) -> None:
        self.shown_path = shown_path
        self.main = main
        self.requirement_lines, self.scenario_lines = line_numbers(delta_path)
        self.blocks: list[str] = []

    def link(self, line: int | None) -> str:
        return f"`{self.shown_path}:{line}`" if line else f"`{self.shown_path}`"

    def added(self, requirement: Requirement) -> None:
        line = self.requirement_lines.get(requirement.name)
        parts = [f"**Requisito «{requirement.name}»** · ADDED · {self.link(line)}"]
        if requirement.sentences:
            parts.append(diff_block([f"+ {s}" for s in requirement.sentences]))
        for scenario in requirement.scenarios:
            parts.append(self.added_scenario(requirement.name, scenario))
        self.blocks.append("\n\n".join(parts))

    def added_scenario(self, requirement_name: str, scenario: Scenario) -> str:
        line = self.scenario_lines.get((requirement_name, scenario.name))
        title = f"**Scenario «{scenario.name}»** · ADDED · {self.link(line)}"
        return scenario_block(title, [f"+ {step}" for step in scenario.steps])

    def removed(self, name: str) -> None:
        old = self.main.get(name)
        if old is None:
            self.blocks.append(f"**Requisito «{name}»** · REMOVED · ⚠ no está en la spec consolidada")
            return
        parts = [f"**Requisito «{name}»** · REMOVED", diff_block([f"- {s}" for s in old.sentences])]
        for scenario in old.scenarios:
            parts.append(
                scenario_block(f"**Scenario «{scenario.name}»** · REMOVED", [f"- {step}" for step in scenario.steps])
            )
        self.blocks.append("\n\n".join(parts))

    def renamed_only(self, old_name: str, new_name: str) -> None:
        line = self.requirement_lines.get(new_name)
        self.blocks.append(f"**Requisito «{old_name}» → «{new_name}»** · RENAMED · {self.link(line)}")

    def modified(self, new: Requirement, old_name: str) -> None:
        tags = "RENAMED · MODIFIED" if old_name != new.name else "MODIFIED"
        title_name = f"«{old_name}» → «{new.name}»" if old_name != new.name else f"«{new.name}»"
        title = f"**Requisito {title_name}** · {tags} · {self.link(self.requirement_lines.get(new.name))}"
        old = self.main.get(old_name)
        if old is None:
            self.blocks.append(f"{title}\n\n⚠ «{old_name}» no está en la spec consolidada.")
            return
        parts = [title]
        if old.sentences != new.sentences:
            parts.append(diff_block(diff_lines(old.sentences, new.sentences)))
        parts += self.scenario_parts(old, new)
        if len(parts) == 1:
            parts.append("Sin cambios reales: el delta copia el requisito tal cual.")
        self.blocks.append("\n\n".join(parts))

    def scenario_parts(self, old: Requirement, new: Requirement) -> list[str]:
        old_by_name = {s.name: s for s in old.scenarios}
        new_names = {s.name for s in new.scenarios}
        gone = [s for s in old.scenarios if s.name not in new_names]
        renamed_from: dict[str, Scenario] = {}
        for scenario in new.scenarios:
            if scenario.name in old_by_name or not gone:
                continue
            best = max(gone, key=lambda candidate: similarity("\n".join(candidate.steps), "\n".join(scenario.steps)))
            if similarity("\n".join(best.steps), "\n".join(scenario.steps)) >= MIN_RENAME_RATIO:
                renamed_from[scenario.name] = best
                gone.remove(best)

        parts: list[str] = []
        unchanged: list[str] = []
        for scenario in new.scenarios:
            line = self.scenario_lines.get((new.name, scenario.name))
            previous = old_by_name.get(scenario.name) or renamed_from.get(scenario.name)
            if previous is None:
                parts.append(self.added_scenario(new.name, scenario))
            elif previous.name != scenario.name:
                tags = "RENAMED (probable)" + (" · MODIFIED" if previous.steps != scenario.steps else "")
                title = f"**Scenario «{previous.name}» → «{scenario.name}»** · {tags} · {self.link(line)}"
                changed = previous.steps != scenario.steps
                parts.append(scenario_block(title, diff_lines(previous.steps, scenario.steps) if changed else None))
            elif previous.steps != scenario.steps:
                title = f"**Scenario «{scenario.name}»** · MODIFIED · {self.link(line)}"
                parts.append(scenario_block(title, diff_lines(previous.steps, scenario.steps)))
            else:
                unchanged.append(f"«{scenario.name}»")
        for scenario in gone:
            parts.append(
                scenario_block(f"**Scenario «{scenario.name}»** · REMOVED", [f"- {step}" for step in scenario.steps])
            )
        if unchanged and parts:
            parts.append(quote("Sin cambios: " + ", ".join(unchanged) + "."))
        return parts


def main() -> None:
    args = sys.argv[1:]
    store = None
    if "--store" in args:
        index = args.index("--store")
        store = args[index + 1]
        del args[index : index + 2]
    if len(args) != 1:
        sys.exit(__doc__)
    change = args[0]

    data = run_openspec(["show", change, "--type", "change", "--diff", "--no-interactive"], store)
    root = Path(data["root"]["path"])
    existing = {spec["id"] for spec in run_openspec(["list", "--specs"], store)["specs"]}

    deltas_by_spec: dict[str, list[dict]] = {}
    for delta in data["deltas"]:
        deltas_by_spec.setdefault(delta["spec"], []).append(delta)

    output: list[str] = []
    for spec, deltas in deltas_by_spec.items():
        delta_path = root / "openspec" / "changes" / change / "specs" / spec / "spec.md"
        shown_path = str(delta_path.relative_to(root)) if delta_path.is_relative_to(root) else str(delta_path)
        if spec not in existing:
            output.append(f"`{spec}` · ADDED · `{shown_path}`")
            continue
        main_spec = run_openspec(["show", spec, "--type", "spec", "--no-interactive"], store)
        report = CapabilityReport(
            delta_path, shown_path, {r["name"]: requirement_of(r) for r in main_spec["requirements"]}
        )
        renames = {d["rename"]["to"]: d["rename"]["from"] for d in deltas if d["operation"] == "RENAMED"}
        modified_names = {d["requirement"]["name"] for d in deltas if d["operation"] == "MODIFIED"}
        for delta in deltas:
            operation = delta["operation"]
            if operation == "ADDED":
                report.added(requirement_of(delta["requirement"]))
            elif operation == "REMOVED":
                report.removed(delta["requirement"]["name"])
            elif operation == "RENAMED" and delta["rename"]["to"] not in modified_names:
                report.renamed_only(delta["rename"]["from"], delta["rename"]["to"])
            elif operation == "MODIFIED":
                new = requirement_of(delta["requirement"])
                report.modified(new, renames.get(new.name, new.name))
        output.append(f"`{spec}` · `{shown_path}`\n\n" + "\n\n".join(report.blocks))

    print("\n\n---\n\n".join(output) if output else "El cambio no tiene specs delta.")


if __name__ == "__main__":
    main()
