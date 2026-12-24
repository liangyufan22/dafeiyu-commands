"""A tiny slash-command registry with aliases, owner-only gates and dispatch."""
from __future__ import annotations

import argparse
import shlex
from dataclasses import dataclass, field


@dataclass
class Context:
    qq: str
    is_owner: bool
    raw: str
    args: list[str] = field(default_factory=list)


class CommandRegistry:
    def __init__(self):
        self.commands: dict[str, callable] = {}
        self.aliases: dict[str, str] = {}
        self.owner_only: set[str] = set()
        self.help_text: dict[str, str] = {}

    def command(self, name: str, aliases: tuple[str, ...] = (), owner_only: bool = False, help: str = ""):
        def deco(fn):
            self.commands[name] = fn
            self.owner_only.add(name) if owner_only else None
            self.help_text[name] = help
            for a in aliases:
                self.aliases[a] = name
            return fn
        return deco

    def dispatch(self, text: str, context: Context) -> str:
        text = (text or "").strip()
        if not text.startswith("/"):
            return "not a command"
        try:
            parts = shlex.split(text[1:])
        except ValueError:
            return "bad arguments"
        if not parts:
            return "empty command"
        name = self.aliases.get(parts[0], parts[0])
        fn = self.commands.get(name)
        if not fn:
            return f"unknown command: {parts[0]}"
        if name in self.owner_only and not context.is_owner:
            return "permission denied"
        context.args = parts[1:]
        return str(fn(context))


def build_default_registry() -> CommandRegistry:
    reg = CommandRegistry()

    @reg.command("help", aliases=("?",), help="查看帮助")
    def _help(ctx: Context) -> str:
        return "\n".join(f"/{k} - {v}" for k, v in sorted(reg.help_text.items()))

    @reg.command("whoami", help="看当前身份")
    def _whoami(ctx: Context) -> str:
        return "你是主人" if ctx.is_owner else "你是普通用户"

    @reg.command("echo", help="复述参数")
    def _echo(ctx: Context) -> str:
        return " ".join(ctx.args)

    @reg.command("mute", owner_only=True, help="静音")
    def _mute(ctx: Context) -> str:
        return "已静音"

    return reg


def demo() -> None:
    reg = build_default_registry()
    owner = Context("10001", True, "")
    friend = Context("20002", False, "")
    for text, ctx in [("/help", owner), ("/whoami", owner), ("/whoami", friend), ("/mute", owner), ("/mute", friend), ("/echo 你好 世界", owner), ("/nope", owner)]:
        print(text, "=>", reg.dispatch(text, ctx).replace("\n", " | "))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="dafeiyu slash commands")
    ap.add_argument("command", nargs="?", default="demo", choices=["demo"])
    ap.parse_args(argv)
    demo()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
