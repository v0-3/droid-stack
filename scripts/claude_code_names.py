"""Turn the Cursor names in a copied pstack file into Claude Code names.

pstack is written for Cursor. Upstream runs it in Claude Code through an adapter file that every
skill tells the agent to read once per session. This module applies that adapter's lexical rows
to the text itself, so no skill needs the adapter. It also renames pstack's poteto-mode,
poteto-help, and poteto-agent to droid-mode, droid-help, and droid-agent (RENAMES). The copy rules
in upstream.lock.json rename their files. sync_upstream.py runs it on every markdown file copied
from pstack, before the patches. Rewrites that need judgment are patches, not rules.

LEFTOVER lists the Cursor names that must not survive. check.py fails on any of them, so a new
upstream sentence with a Cursor name stops the sync until it gets a rule here or a patch.
"""
import json, re
from pathlib import Path

PLUGIN = "droid-stack"  # the name in .claude-plugin/plugin.json. Plugin agents are called <plugin>:<agent>
PSTACK = json.loads((Path(__file__).resolve().parent.parent / "upstream.lock.json").read_text())["sources"]["pstack"]
GUIDE = f"{PSTACK['repo']}/blob/{PSTACK['sha']}/{PSTACK['root']}/docs/guide/"
HELP = "skills/droid-help/"  # these files hand the user commands to type

ADAPTER_LINE = re.compile(
    r"In Claude Code, read \[the Claude Code adapter\]\([^)]*\) once per session before you follow this skill\. "
    r"It maps the Cursor names in pstack skills to Claude Code\.\n\n"
)
RESOLVER = (
    "A skill named in this file is a folder beside this one. Read `../<name>/SKILL.md` and follow it. "
    "A principle is `../principle-<name>/SKILL.md`.\n\n"
)
SLUG = "`~/.claude/projects/<slug>/` (`<slug>` is the workspace path with each `/` and `.` changed to `-`"

# Links to upstream guide pages keep the upstream file names
RENAMES = [
    (r"(?<!docs/guide/\d\d-)poteto", "droid"),
    (r"\bPoteto\b", "Droid"),
]

RULES = [
    *RENAMES,
    # Agent frontmatter. Claude Code takes a model alias and an effort, and ignores is_background
    (r"(?m)^model: claude-(opus|fable|sonnet|haiku)-\d+-\d+-(low|medium|high|xhigh|max)(?:-fast)?$", r"model: \1\neffort: \2"),
    (r"(?m)^is_background: (?:true|false)\n", ""),
    # Tools and subagent fields
    (r"`Task`", "`Agent`"),
    (r"\bTask (tool|subagent|call|spawn)", r"Agent \1"),
    (r"\ba Agent\b", "an Agent"),
    (r"\bAskQuestion\b", "AskUserQuestion"),
    (r"\bgeneralPurpose\b", "general-purpose"),
    (r'subagent_type: "(droid-agent|comment-sicko)"', rf'subagent_type: "{PLUGIN}:\1"'),
    (r" with `run_in_background: true`", ""),
    (r"\btodolist tool\b", "todo list"),
    (r"\btodolist\b", "todo list"),
    # Models: `claude-opus-5-5-xhigh-fast` is model opus at effort xhigh
    (r"claude-(opus|fable|sonnet|haiku)-\d+-\d+-(low|medium|high|xhigh|max)(?:-fast)?", r"\1 \2"),
    # Paths
    (r"~/\.cursor/rules/pstack-models\.mdc", "~/.claude/rules/pstack-models.md"),
    (r"pstack-models\.mdc", "pstack-models.md"),
    (r"\.cursor/skills/", ".claude/skills/"),
    (r"~/\.cursor/plugins/", "~/.claude/plugins/"),
    (r"\.cursor-plugin/plugin\.json", ".claude-plugin/plugin.json"),
    # The guide is not vendored. Its links go to the upstream copy at the pinned commit
    (r"\]\((?:\.\./)+docs/guide/", "](" + GUIDE),
    # Transcripts
    (r"the active workspace's `agent-transcripts/` directory \(the system prompt names (?:the|this) path\)",
     "this workspace's transcript folder, " + SLUG + ")"),
    (r"the active workspace's `agent-transcripts/` directory \(the system prompt names the path\. ",
     "this workspace's transcript folder, " + SLUG + ". "),
    (r"~/\.cursor/projects/", "~/.claude/projects/"),
    # Cursor built-ins that Claude Code also has
    (r"Cursor's `/loop` command \(a built-in, not a pstack skill\)", "the `/loop` command"),
    (r"Cursor's `/loop`", "`/loop`"),
]

LEFTOVER = [
    r"`Task`|\bTask (tool|subagent|call|spawn)",
    r"\bAskQuestion\b",
    r"\bgeneralPurpose\b",
    r"run_in_background|cloud_base_branch|file_attachments",
    r'environment: "(cloud|local)"',
    r"readonly: (true|false)",
    r"\bclaude-[a-z]+-\d|\bgemini-|\bgrok-\d|\bgpt-\d",
    r"pstack-models\.mdc|\.cursor(/|-plugin)|agent-transcripts",
    r"\bCursor\b|[Cc]loud[- ]agent",
    r"docs/harness|Claude Code adapter",
    r"another vendor|vendor's model",
    r"^is_background:|^model: \S+ \S",
]


def typed_command(names):
    """Matches a skill written as a bare slash command, such as `/tdd`, and not a path such as `../tdd/SKILL.md`."""
    return re.compile(r"(?<![\w/.:-])/(" + "|".join(sorted(names, key=len, reverse=True)) + r")(?![\w-])")


def rewrite(rel, text, names):
    """rel is the path inside the plugin. names is the set of skill folder names in the set.

    A SKILL.md that names another skill gets one line that says where that skill's file is, because
    Claude Code's Skill tool refuses a slash-only skill. droid-mode already carries that line.
    A file under HELP gets the plugin prefix on every skill command, because the user types what it shows.
    """
    text = ADAPTER_LINE.sub("", text)
    for pattern, repl in RULES:
        text = re.sub(pattern, repl, text)
    if rel.endswith("/SKILL.md") and "Bundled skills live at" not in text and RESOLVER not in text:
        body = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
        own = rel.split("/")[-2]
        named = [n for n in re.findall(r"\*\*([a-z0-9-]+)\*\* (?:principle )?skill", body)
                 if n != own and (n in names or f"principle-{n}" in names)]
        typed = [n for n in re.findall(r"`/([a-z][a-z0-9-]+)`", body) if n != own and n in names]
        linked = re.search(r"\]\(\.\./[a-z0-9-]+/SKILL\.md\)", body)
        if named or (typed and not linked):
            head = re.search(r"^# .*\n\n", text, flags=re.M)
            at = head.end() if head else re.match(r"\A---\n.*?\n---\n\n?", text, flags=re.S).end()
            text = text[:at] + RESOLVER + text[at:]
    if rel.startswith(HELP):
        text = typed_command(names).sub(rf"/{PLUGIN}:\1", text)
    return text
