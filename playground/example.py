"""Playground — interactive chat with a synapse agent using Rich output.

Run: uv run python playground/example.py
Requires: Ollama running with qwen3:14b pulled.
"""

from __future__ import annotations

import asyncio
import json
from io import StringIO

from rich.console import Console
from rich.panel import Panel
from rich.text import Text

from synapse.agent import Agent
from synapse.types import ChunkType

console = Console()


def _print_indented(renderable: object, depth: int) -> None:
    """Print a Rich renderable with │ bars prefixed on every line."""
    if depth == 0:
        console.print(renderable)
        return
    # Render into a temporary buffer with ANSI styling
    buf = StringIO()
    tmp = Console(file=buf, width=console.width - depth * 2, force_terminal=True)
    tmp.print(renderable)
    bar = "│ " * depth
    for line in buf.getvalue().rstrip("\n").split("\n"):
        console.print(Text.assemble((bar, "dim"), Text.from_ansi(line)))


def print_tool_call(name: str, args: dict, depth: int = 0) -> None:
    """Display a tool call in a styled panel."""
    args_lines = json.dumps(args, indent=2) if args else ""
    content = f"[bold cyan]{name}[/bold cyan]"
    if args_lines:
        content += f"\n{args_lines}"
    style = "dim yellow" if depth else "yellow"
    panel = Panel(
        content, title="[yellow]Tool Call[/yellow]", border_style=style, expand=False
    )
    _print_indented(panel, depth)


def print_tool_result(
    name: str,
    content: str,
    is_error: bool = False,
    depth: int = 0,
) -> None:
    """Display a tool result in a styled panel."""
    style = "red" if is_error else "green"
    if depth:
        style = f"dim {style}"
    title = f"[{style}]{'Error' if is_error else 'Result'}: {name}[/{style}]"
    display = content[:500] + "..." if len(content) > 500 else content
    panel = Panel(display, title=title, border_style=style, expand=False)
    _print_indented(panel, depth)


def _print_streamed(text: str, depth: int, at_line_start: bool) -> None:
    """Print streamed text, inserting │ prefixes only at line starts."""
    if not text:
        return
    bar = "[dim]" + "│ " * depth + "[/dim]" if depth else ""
    lines = text.split("\n")
    for i, segment in enumerate(lines):
        if i > 0:
            console.print()  # emit the newline
            at_line_start = True
        if segment:
            if at_line_start and bar:
                console.print(bar, end="", highlight=False)
            console.print(segment, end="", highlight=False)
            at_line_start = False


async def main() -> None:

    model = "ollama_chat/qwen3:14b"

    agent = Agent(project="playground", model=model, thinking=False)

    console.print(
        Panel(
            f"[bold]Synapse Playground[/bold] - Running {model}\n"
            "Interactive chat with streaming + tool display.\n"
            "Type [cyan]quit[/cyan] to exit.",
            border_style="blue",
        )
    )

    # print current tools and skills
    console.print("\n[bold magenta]Registered Tools:[/bold magenta]")
    for tool_name in agent._registry.names:
        console.print(f"  [cyan]{tool_name}[/cyan]")

    console.print("\n[bold magenta]Loaded Skills:[/bold magenta]")
    for skill in agent._skills:
        console.print(f"  [cyan]{skill.name}[/cyan]")

    chat_id = None
    while True:
        try:
            user_input = console.input("\n[bold green]You:[/bold green] ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if user_input.lower() in ("quit", "exit"):
            break
        if not user_input:
            continue

        console.print("\n[bold blue]Agent:[/bold blue] ", end="")
        at_line_start = False  # we just printed "Agent: "
        prev_depth = 0
        try:
            async for chunk in agent.stream(user_input, chat_id=chat_id):
                depth = len(chunk.agent_path)

                # Show subagent header/footer on depth transitions
                if depth > prev_depth:
                    if not at_line_start:
                        console.print()
                        at_line_start = True
                    for d in range(prev_depth, depth):
                        bar = "[dim]" + "│ " * d + "┌─[/dim] "
                        sid = chunk.agent_path[d][:8]
                        console.print(f"{bar}[dim]Subagent ({sid}…)[/dim]")
                elif depth < prev_depth:
                    if not at_line_start:
                        console.print()
                        at_line_start = True
                    for d in range(prev_depth - 1, depth - 1, -1):
                        bar = "[dim]" + "│ " * d + "└─[/dim] "
                        console.print(f"{bar}[dim]done[/dim]")
                prev_depth = depth

                if chunk.type == ChunkType.TOKEN:
                    _print_streamed(chunk.delta, depth, at_line_start)
                    at_line_start = chunk.delta.endswith("\n")

                elif chunk.type == ChunkType.TOOL_CALL and chunk.tool_call:
                    if not at_line_start:
                        console.print()
                    print_tool_call(
                        chunk.tool_call.name,
                        chunk.tool_call.arguments,
                        depth=depth,
                    )
                    at_line_start = True

                elif chunk.type == ChunkType.TOOL_RESULT and chunk.tool_result:
                    if not at_line_start:
                        console.print()
                    print_tool_result(
                        chunk.tool_result.name,
                        chunk.tool_result.content,
                        chunk.tool_result.is_error,
                        depth=depth,
                    )
                    at_line_start = True

                elif chunk.type == ChunkType.INPUT_REQUEST and chunk.input_request:
                    if not at_line_start:
                        console.print()
                    req = chunk.input_request
                    console.print()
                    if req.options:
                        console.print(f"[bold]{req.prompt}[/bold]")
                        for i, opt in enumerate(req.options, 1):
                            label = opt.get("label", str(opt))
                            console.print(f"  [cyan]{i}.[/cyan] {label}")
                        answer = input("Your choice: ").strip()
                    else:
                        answer = input(f"{req.prompt}: ").strip()
                    req.respond(answer)
                    at_line_start = True

                elif chunk.final and chunk.result:
                    chat_id = chunk.result.chat_id
                    usage = chunk.result.usage
                    if not at_line_start:
                        console.print()
                    if usage.total_tokens > 0:
                        console.print(
                            f"  [dim]({usage.prompt_tokens} in / "
                            f"{usage.completion_tokens} out, "
                            f"{chunk.result.iterations} iterations)[/dim]"
                        )
        except KeyboardInterrupt:
            console.print("\n[yellow]Interrupted[/yellow]")
        except Exception as e:
            console.print(f"\n[red]Error: {e}[/red]")

    console.print("\n[dim]Goodbye![/dim]")


if __name__ == "__main__":
    asyncio.run(main())
