import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from .dj import suggest
from .system import collect_info

app = typer.Typer()
console = Console()


def format_bytes(n: int) -> str:
    for unit in ("B", "KiB", "MiB", "GiB", "TiB"):
        if abs(n) < 1024:
            return f"{n:.1f}{unit}" if unit != "B" else f"{n}{unit}"
        n //= 1024
    return f"{n:.1f}PiB"


def render_system(info):
    table = Table.grid(padding=(0, 1))
    table.add_column(width=2)
    table.add_column(style="bold", no_wrap=True)
    table.add_column()

    table.add_row("🖥", "OS:", info.os)
    table.add_row("🐧", "Kernel:", info.kernel)
    table.add_row("⏱", "Uptime:", info.uptime)
    table.add_row("🐚", "Shell:", info.shell)

    cpu_label = f"{info.cpu} ({info.cpu_cores})" if info.cpu_cores else info.cpu
    table.add_row("🧠", "CPU:", cpu_label)

    ram_str = f"{format_bytes(info.ram_used)} / {format_bytes(info.ram_total)}"
    table.add_row("💾", "RAM:", ram_str)

    if info.docker_running is not None:
        table.add_row("🐳", "Docker:", f"{info.docker_running} containers")
    else:
        table.add_row("🐳", "Docker:", "[dim]N/A[/dim]")

    if info.packages is not None:
        table.add_row("📦", "Packages:", str(info.packages))
    else:
        table.add_row("📦", "Packages:", "[dim]N/A[/dim]")

    console.print(Panel(table, border_style="cyan"))


def render_dj(video):
    panel = Panel(
        f"[bold yellow]{video.title}[/]\n"
        f"→ {video.url}\n"
        f"[dim]👁  {video.views or 'N/A'} views[/dim]"
        + (
            f" · {video.published.strftime('%b %d, %Y')}"
            if video.published
            else ""
        ),
        title="[bold magenta]🎧  Today's Set Suggestion[/]",
        border_style="magenta",
    )
    console.print(panel)


@app.callback(invoke_without_command=True)
def main(
    ctx: typer.Context,
    system_only: bool = typer.Option(
        False, "--no-dj", "--system-only", help="Show system info only"
    ),
    set_only: bool = typer.Option(
        False, "--set-only", help="Show DJ set suggestion only"
    ),
):
    if ctx.invoked_subcommand is not None:
        return

    show_system = not set_only
    show_dj = not system_only

    if show_system:
        info = collect_info()
        render_system(info)

    if show_dj:
        video = suggest()
        if video:
            render_dj(video)
        else:
            console.print(
                Panel(
                    "[yellow]Could not fetch DJ set suggestions. "
                    "Check your internet connection or try again later.[/]",
                    title="[bold]🎧  Today's Set Suggestion[/]",
                    border_style="yellow",
                )
            )
