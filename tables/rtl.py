#!/usr/bin/env python3
# Copyright 2026 Nan Fang
# SPDX-License-Identifier: Apache-2.0
"""Read module parameters, ports and top-level parameter overrides from SystemVerilog.

Only what the table checks need, read with regular expressions rather than a full parser:

- a module's header: its parameters (type, name, default expression) and its ports
  (direction, type, name), in the ANSI style OpenTitan uses;
- the instances of a module in Earl Grey's generated top-level RTL, with the parameter
  overrides each instance passes;
- simple constant expressions: decimal, hexadecimal and sized literals, 'True'/'False',
  replication of a one-bit literal ({N{1'b1}}), sizes like 32KiB, and names of other
  parameters or package constants that resolve to one of those.

Anything else is reported as not evaluated, never guessed.

Uses only the Python standard library.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

COMMENT_LINE_RE = re.compile(r"//[^\n]*")
COMMENT_BLOCK_RE = re.compile(r"/\*.*?\*/", re.S)
MODULE_RE = re.compile(r"^\s*module\s+(\w+)", re.M)
PARAM_RE = re.compile(r"^\s*(?:parameter|localparam)\s+(.*?)\s*([A-Za-z_]\w*)\s*(\[[^\]]*\])*\s*=\s*(.+)$", re.S)
PORT_RE = re.compile(r"^\s*(input|output|inout)\b\s*(.*?)\s*([A-Za-z_]\w*)\s*((?:\[[^\]]*\]\s*)*)$", re.S)
INSTANCE_RE = re.compile(r"\b(\w+)\s*#\s*\((.*?)\)\s*(u_\w+)\s*\(", re.S)
OVERRIDE_RE = re.compile(r"\.(\w+)\s*\(")
PKG_PARAM_RE = re.compile(r"\b(?:parameter|localparam)\b[^;=]*?\b([A-Za-z_]\w*)\s*(?:\[[^\]]*\]\s*)*=\s*([^;]+);")


def strip_comments(text: str) -> str:
    return COMMENT_LINE_RE.sub("", COMMENT_BLOCK_RE.sub("", text))


def line_of(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def split_top(text: str, sep: str = ",") -> list[tuple[int, str]]:
    """Split at separators outside brackets; returns (offset, part) pairs."""
    out, depth, start = [], 0, 0
    for i, ch in enumerate(text):
        if ch in "([{":
            depth += 1
        elif ch in ")]}":
            depth -= 1
        elif ch == sep and depth == 0:
            out.append((start, text[start:i]))
            start = i + 1
    out.append((start, text[start:]))
    return out


def matching(text: str, open_pos: int) -> int:
    """Position of the bracket that closes the one at open_pos."""
    pairs = {"(": ")", "[": "]", "{": "}"}
    stack = []
    for i in range(open_pos, len(text)):
        ch = text[i]
        if ch in pairs:
            stack.append(pairs[ch])
        elif stack and ch == stack[-1]:
            stack.pop()
            if not stack:
                return i
    return -1


def blank_comments(text: str) -> str:
    """Comments replaced by spaces of the same length, so offsets and lines are kept."""
    def blank(m):
        return re.sub(r"[^\n]", " ", m.group(0))
    return COMMENT_LINE_RE.sub(blank, COMMENT_BLOCK_RE.sub(blank, text))


@dataclass
class Param:
    name: str
    type: str
    default: str
    line: int


@dataclass
class Port:
    name: str
    direction: str
    type: str
    line: int


@dataclass
class Module:
    name: str
    file: str
    params: dict[str, Param] = field(default_factory=dict)
    ports: dict[str, Port] = field(default_factory=dict)


def parse_module(text: str, rel: str, name: str | None = None) -> Module | None:
    """The parameters and ports of a module (the first one, or the one named)."""
    code = blank_comments(text)
    for m in MODULE_RE.finditer(code):
        if name and m.group(1) != name:
            continue
        mod = Module(m.group(1), rel)
        pos = m.end()
        while True:   # skip "import pkg::*;" between the module name and its header
            im = re.compile(r"\s*import\b[^;]*;").match(code, pos)
            if not im:
                break
            pos = im.end()
        hm = re.compile(r"\s*#\s*\(").match(code, pos)
        paren_pos = code.find("(", pos)
        if hm:
            open_p = hm.end() - 1
            close_p = matching(code, open_p)
            for off, part in split_top(code[open_p + 1:close_p]):
                pm = PARAM_RE.match(part)
                if pm:
                    lead = len(part) - len(part.lstrip())
                    mod.params[pm.group(2)] = Param(pm.group(2), " ".join(pm.group(1).split()),
                                                    " ".join(pm.group(4).split()),
                                                    line_of(code, open_p + 1 + off + lead))
            paren_pos = code.find("(", close_p + 1)
        close_p = matching(code, paren_pos)
        last_dir, last_type = None, ""
        for off, part in split_top(code[paren_pos + 1:close_p]):
            pm = PORT_RE.match(part)
            lead = len(part) - len(part.lstrip())
            if pm:
                last_dir, last_type = pm.group(1), " ".join(pm.group(2).split())
                dims = " ".join(pm.group(4).split())
                typ = last_type + (" " + dims if dims else "")
                mod.ports[pm.group(3)] = Port(pm.group(3), last_dir, typ.strip(),
                                              line_of(code, paren_pos + 1 + off + lead))
            elif last_dir and re.fullmatch(r"\s*[A-Za-z_]\w*\s*", part):
                # "input a, b": a port that repeats the previous direction and type.
                mod.ports[part.strip()] = Port(part.strip(), last_dir, last_type,
                                               line_of(code, paren_pos + 1 + off + lead))
        return mod
    return None


@dataclass
class Instance:
    module: str
    name: str
    file: str
    line: int
    overrides: dict[str, tuple[str, int]]   # parameter -> (expression, line)


def parse_instances(text: str, rel: str) -> list[Instance]:
    code = blank_comments(text)
    out = []
    for m in INSTANCE_RE.finditer(code):
        body_start = m.start(2)
        overrides = {}
        for off, part in split_top(m.group(2)):
            om = OVERRIDE_RE.search(part)
            if not om:
                continue
            open_p = part.index("(", om.start())
            close_p = matching(part, open_p)
            expr = " ".join(part[open_p + 1:close_p].split())
            overrides[om.group(1)] = (expr, line_of(code, body_start + off + om.start()))
        out.append(Instance(m.group(1), m.group(3), rel, line_of(code, m.start(3)), overrides))
    return out


def _lookup(name: str, pkg: str | None, consts: dict[str, str], packages):
    if pkg and packages is not None:
        pconsts = packages(pkg)
        if name in pconsts:
            return pconsts[name], pconsts
    if name in consts:
        return consts[name], consts
    return None, consts


def evaluate_sized(expr: str, consts: dict[str, str] | None = None, depth: int = 0,
                   packages=None) -> tuple[int, int] | None:
    """(value, width in bits) of a sized constant: a sized literal, a concatenation or
    replication of sized constants, a name defined as one, or a bit slice of one."""
    consts = consts or {}
    e = expr.strip().strip("`").strip()
    if depth > 8 or not e:
        return None
    while e.startswith("(") and matching(e, 0) == len(e) - 1:
        e = e[1:-1].strip()
    m = SIZED_RE.match(e)
    if m and m.group(1):
        digits = m.group(4).replace("_", "")
        if re.search(r"[xXzZ]", digits):
            return None
        return int(digits, {"h": 16, "b": 2, "d": 10}[m.group(3).lower()]), int(m.group(1))
    if e.startswith("{") and matching(e, 0) == len(e) - 1:
        inner = e[1:-1].strip()
        rm = re.match(r"^(.+?)\s*(\{.*\})$", inner, re.S)
        if rm and matching(rm.group(2), 0) == len(rm.group(2)) - 1 and "," not in rm.group(1):
            n = evaluate(rm.group(1), consts, depth + 1, packages)
            part = evaluate_sized(rm.group(2), consts, depth + 1, packages)
            if n is None or part is None:
                return None
            v, w = 0, 0
            for _ in range(n):
                v, w = (v << part[1]) | part[0], w + part[1]
            return v, w
        v, w = 0, 0
        for _, part in split_top(inner):
            pv = evaluate_sized(part, consts, depth + 1, packages)
            if pv is None:
                return None
            v, w = (v << pv[1]) | pv[0], w + pv[1]
        return v, w
    m = re.fullmatch(r"(?:(\w+)::)?(\w+)\s*\[\s*([^\]:]+?)\s*(?::\s*([^\]]+?)\s*)?\]", e)
    if m:
        definition, scope = _lookup(m.group(2), m.group(1), consts, packages)
        if definition is None:
            return None
        whole = evaluate_sized(definition, scope, depth + 1, packages)
        hi = evaluate(m.group(3), consts, depth + 1, packages)
        lo = evaluate(m.group(4), consts, depth + 1, packages) if m.group(4) else hi
        if whole is None or hi is None or lo is None or hi < lo or hi >= whole[1]:
            return None
        return (whole[0] >> lo) & ((1 << (hi - lo + 1)) - 1), hi - lo + 1
    m = re.fullmatch(r"(?:(\w+)::)?([A-Za-z_]\w*)", e)
    if m:
        definition, scope = _lookup(m.group(2), m.group(1), consts, packages)
        if definition is None or definition.strip() == e:
            return None
        return evaluate_sized(definition, scope, depth + 1, packages)
    return None


class Design:
    """The modules of an OpenTitan checkout, found by name, and Earl Grey's instances."""

    TOP_DIR = "hw/top_earlgrey/rtl/autogen"
    SEARCH = ("hw/ip", "hw/top_earlgrey/ip_autogen", "hw/top_earlgrey/rtl", "hw/ip_templates")
    PACKAGE_SEARCH = ("hw/ip", "hw/top_earlgrey", "hw/ip_templates")

    def __init__(self, root: Path):
        self.root = root
        self._files: dict[str, Path] | None = None
        self._modules: dict[str, Module | None] = {}
        self._instances: list[Instance] | None = None
        self._constants: dict[str, dict[str, tuple[str, str, int]]] = {}

    def _index(self) -> dict[str, Path]:
        if self._files is None:
            self._files = {}
            for base in self.SEARCH:
                for path in sorted((self.root / base).rglob("*.sv")):
                    rel = path.relative_to(self.root).as_posix()
                    if "/dv/" in rel or "/fpv/" in rel or "/pre_dv/" in rel:
                        continue
                    for m in MODULE_RE.finditer(path.read_text(encoding="utf-8", errors="replace")):
                        self._files.setdefault(m.group(1), path)
        return self._files

    def module(self, name: str) -> Module | None:
        if name not in self._modules:
            path = self._index().get(name)
            self._modules[name] = (parse_module(path.read_text(encoding="utf-8"),
                                                path.relative_to(self.root).as_posix(), name)
                                   if path else None)
        return self._modules[name]

    def module_names(self) -> list[str]:
        return list(self._index())

    def top_constants(self) -> dict[str, str]:
        """Earl Grey's top-level parameters, with the overrides of the ASIC chip top."""
        if not hasattr(self, "_top_consts"):
            consts: dict[str, str] = {}
            top = self.module("top_earlgrey")
            if top is not None:
                consts.update({p.name: p.default for p in top.params.values()})
            chip = self.root / self.TOP_DIR / "chip_earlgrey_asic.sv"
            if chip.is_file():
                for inst in parse_instances(chip.read_text(encoding="utf-8"), ""):
                    if inst.module == "top_earlgrey":
                        consts.update({k: v for k, (v, _) in inst.overrides.items()})
            self._top_consts = consts
        return self._top_consts

    def instances(self, module: str) -> list[Instance]:
        if self._instances is None:
            self._instances = []
            for name in ("top_earlgrey.sv", "earlgrey_pd_main.sv", "earlgrey_pd_aon.sv"):
                path = self.root / self.TOP_DIR / name
                if path.is_file():
                    self._instances.extend(parse_instances(path.read_text(encoding="utf-8"),
                                                           path.relative_to(self.root).as_posix()))
        return [i for i in self._instances if i.module == module]

    def _package_index(self) -> dict[str, Path]:
        if not hasattr(self, "_packages"):
            self._packages = {}
            for base in self.PACKAGE_SEARCH:
                for path in sorted((self.root / base).rglob("*_pkg.sv")):
                    rel = path.relative_to(self.root).as_posix()
                    if "/dv/" in rel:
                        continue
                    m = re.search(r"^\s*package\s+(\w+)", path.read_text(encoding="utf-8", errors="replace"), re.M)
                    if m:
                        self._packages.setdefault(m.group(1), path)
        return self._packages

    def constant_defs(self, module: Module) -> dict[str, tuple[str, str, int]]:
        """Parameter and localparam definitions visible to a module, as (expression, file,
        line): its own parameters, the localparams in its body, and those of the packages it
        imports, of the packages in its directory and of top_pkg."""
        if module.name in self._constants:
            return self._constants[module.name]
        consts: dict[str, tuple[str, str, int]] = {}
        for p in module.params.values():
            consts[p.name] = (p.default, module.file, p.line)
        mod_path = self.root / module.file
        text = mod_path.read_text(encoding="utf-8")
        code = blank_comments(text)
        paths = []
        for pkg in re.findall(r"\bimport\s+(\w+)::", code):
            if pkg in self._package_index():
                paths.append(self._package_index()[pkg])
        paths += sorted(mod_path.parent.glob("*_pkg.sv"))
        paths += [self.root / "hw/top_earlgrey/rtl/top_pkg.sv"]
        for path in [mod_path] + paths:
            if not path.is_file():
                continue
            ptext = blank_comments(path.read_text(encoding="utf-8"))
            prel = path.relative_to(self.root).as_posix()
            for m in PKG_PARAM_RE.finditer(ptext):
                consts.setdefault(m.group(1), (" ".join(m.group(2).split()), prel,
                                               line_of(ptext, m.start(1))))
        self._constants[module.name] = consts
        return consts

    def constants(self, module: Module) -> dict[str, str]:
        return {k: v[0] for k, v in self.constant_defs(module).items()}

    def package_constants(self, pkg: str) -> dict[str, str]:
        if not hasattr(self, "_pkg_consts"):
            self._pkg_consts = {}
        if pkg not in self._pkg_consts:
            path = self._package_index().get(pkg)
            consts = {}
            if path is not None:
                for m in PKG_PARAM_RE.finditer(strip_comments(path.read_text(encoding="utf-8"))):
                    consts.setdefault(m.group(1), " ".join(m.group(2).split()))
            self._pkg_consts[pkg] = consts
        return self._pkg_consts[pkg]


SIZE_RE = re.compile(r"^(\d+)\s*(KiB|MiB|kB|KB)$")
SIZED_RE = re.compile(r"^(\d+)?'([sS]?)([hHbBdD])\s*([0-9a-fA-F_xXzZ]+)$")
REPL_RE = re.compile(r"^\{\s*(.+?)\s*\{\s*1'b([01])\s*\}\s*\}$")
CAST_RE = re.compile(r"^(?:\w+|\d+)'\((.+)\)$")


def evaluate(expr: str, consts: dict[str, str] | None = None, depth: int = 0,
             packages=None) -> int | None:
    """The value of a simple constant expression, or None if it is not one.

    packages, if given, is a function from a package name to that package's constants, used
    for names written as pkg::NAME."""
    consts = consts or {}
    e = expr.strip().strip("`").strip()
    if depth > 8 or not e:
        return None
    while e.startswith("(") and matching(e, 0) == len(e) - 1:
        e = e[1:-1].strip()

    def ev(x):
        return evaluate(x, consts, depth + 1, packages)

    if e in ("True", "true", "1'b1"):
        return 1
    if e in ("False", "false", "1'b0", "'0"):
        return 0
    m = SIZE_RE.match(e)
    if m:
        return int(m.group(1)) * {"KiB": 1024, "KB": 1024, "kB": 1000, "MiB": 1 << 20}[m.group(2)]
    m = SIZED_RE.match(e)
    if m:
        digits = m.group(4).replace("_", "")
        if re.search(r"[xXzZ]", digits):
            return None
        return int(digits, {"h": 16, "b": 2, "d": 10}[m.group(3).lower()])
    if re.fullmatch(r"0x[0-9a-fA-F_]+", e):
        return int(e.replace("_", ""), 16)
    if re.fullmatch(r"\d[\d_]*", e):
        return int(e.replace("_", ""))
    m = REPL_RE.match(e)
    if m:
        n = ev(m.group(1))
        return None if n is None else (int("1" * n, 2) if m.group(2) == "1" and n > 0 else 0)
    if e.startswith("{") or re.fullmatch(r"(?:\w+::)?\w+\s*\[[^\]]+\]", e):
        vw = evaluate_sized(e, consts, depth + 1, packages)
        return vw[0] if vw else None
    m = CAST_RE.match(e)
    if m:
        return ev(m.group(1))
    m = re.fullmatch(r"(?:(\w+)::)?([A-Za-z_]\w*)", e)
    if m:
        pkg, name = m.group(1), m.group(2)
        if pkg and packages is not None:
            pconsts = packages(pkg)
            if name in pconsts:
                return evaluate(pconsts[name], pconsts, depth + 1, packages)
        if name in consts and consts[name].strip() != e:
            return ev(consts[name])
        return None
    # Sums and differences at the top level, then products.
    for ops in ("+-", "*"):
        parts, depth_b, start = [], 0, 0
        for i, ch in enumerate(e):
            if ch in "([{":
                depth_b += 1
            elif ch in ")]}":
                depth_b -= 1
            elif ch in ops and depth_b == 0 and i > 0 and e[i - 1] != "'":
                parts.append(e[start:i])
                parts.append(ch)
                start = i + 1
        if len(parts) > 0:
            parts.append(e[start:])
            total = ev(parts[0])
            for op, term in zip(parts[1::2], parts[2::2]):
                v = ev(term)
                if total is None or v is None:
                    return None
                total = total + v if op == "+" else total - v if op == "-" else total * v
            return total
    return None
