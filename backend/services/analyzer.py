import ast
import re

# ── Phase 1: Pure AST static analysis (no ML needed) ──────────────────────────
# In Phase 2 you'll add CodeBERT on top of this.

def analyze_code(code: str, language: str) -> dict:
    """
    Main entry point. Routes to the right analyzer per language.
    Returns { bugs: [...], summary: "..." }
    """
    if language == "python":
        bugs = _analyze_python(code)
    elif language in ("java", "c++", "cpp", "c"):
        bugs = _analyze_generic(code, language)
    else:
        bugs = [{"type": "unsupported", "line": 0,
                 "severity": "info",
                 "message": f"Language '{language}' not fully supported yet."}]

    severity_order = {"high": 0, "medium": 1, "low": 2, "info": 3}
    bugs.sort(key=lambda b: severity_order.get(b["severity"], 9))

    summary = _build_summary(bugs)
    return {"bugs": bugs, "summary": summary, "language": language}


# ── Python AST Analysis ────────────────────────────────────────────────────────

def _analyze_python(code: str) -> list:
    bugs = []

    # 1. Try to parse — catches pure syntax errors immediately
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return [{
            "type":     "SyntaxError",
            "line":     e.lineno or 0,
            "severity": "high",
            "message":  f"Syntax error: {e.msg}"
        }]

    # 2. Walk the AST for common bug patterns
    visitor = PythonBugVisitor()
    visitor.visit(tree)
    bugs.extend(visitor.bugs)

    # 3. Regex-based checks (things AST misses)
    bugs.extend(_regex_checks_python(code))

    return bugs


class PythonBugVisitor(ast.NodeVisitor):
    """Walks the Python AST and flags common bug patterns."""

    def __init__(self):
        self.bugs = []
        self._defined_vars = set()

    # --- bare except ---
    def visit_ExceptHandler(self, node):
        if node.type is None:
            self.bugs.append({
                "type":     "BareExcept",
                "line":     node.lineno,
                "severity": "medium",
                "message":  "Bare 'except:' catches everything including KeyboardInterrupt. "
                            "Use 'except Exception:' or a specific exception type."
            })
        self.generic_visit(node)

    # --- mutable default argument ---
    def visit_FunctionDef(self, node):
        for default in node.args.defaults:
            if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                self.bugs.append({
                    "type":     "MutableDefaultArgument",
                    "line":     node.lineno,
                    "severity": "high",
                    "message":  f"Function '{node.name}' uses a mutable default argument "
                                f"(list/dict/set). This is shared across all calls — use None instead."
                })
        self.generic_visit(node)

    # --- == None instead of is None ---
    def visit_Compare(self, node):
        for op, comp in zip(node.ops, node.comparators):
            if isinstance(op, ast.Eq) and isinstance(comp, ast.Constant) and comp.value is None:
                self.bugs.append({
                    "type":     "EqualityWithNone",
                    "line":     node.lineno,
                    "severity": "low",
                    "message":  "Use 'is None' instead of '== None' for identity checks."
                })
            if isinstance(op, ast.NotEq) and isinstance(comp, ast.Constant) and comp.value is None:
                self.bugs.append({
                    "type":     "EqualityWithNone",
                    "line":     node.lineno,
                    "severity": "low",
                    "message":  "Use 'is not None' instead of '!= None' for identity checks."
                })
        self.generic_visit(node)

    # --- division inside integer context (potential ZeroDivisionError) ---
    def visit_BinOp(self, node):
        if isinstance(node.op, ast.Div):
            # Flag literal zero divisor
            if isinstance(node.right, ast.Constant) and node.right.value == 0:
                self.bugs.append({
                    "type":     "ZeroDivision",
                    "line":     node.lineno,
                    "severity": "high",
                    "message":  "Division by literal zero detected — this will raise ZeroDivisionError."
                })
        self.generic_visit(node)

    # --- unreachable code after return ---
    def visit_FunctionDef(self, node):  # noqa: F811
        for i, stmt in enumerate(node.body[:-1]):
            if isinstance(stmt, ast.Return):
                self.bugs.append({
                    "type":     "UnreachableCode",
                    "line":     node.body[i + 1].lineno,
                    "severity": "medium",
                    "message":  "Code after 'return' is unreachable."
                })
                break
        # Check mutable defaults (re-check here since we overrode the method)
        for default in node.args.defaults:
            if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                self.bugs.append({
                    "type":     "MutableDefaultArgument",
                    "line":     node.lineno,
                    "severity": "high",
                    "message":  f"Function '{node.name}' uses a mutable default argument. "
                                "Use None instead."
                })
        self.generic_visit(node)


def _regex_checks_python(code: str) -> list:
    bugs = []
    lines = code.splitlines()
    for i, line in enumerate(lines, start=1):
        # print used for debugging left in code
        if re.match(r"^\s*print\s*\(", line) and "# debug" not in line.lower():
            bugs.append({
                "type":     "DebugPrint",
                "line":     i,
                "severity": "low",
                "message":  "Debug print statement found. Remove before production."
            })
        # TODO / FIXME comments
        if re.search(r"\b(TODO|FIXME|HACK|XXX)\b", line, re.IGNORECASE):
            bugs.append({
                "type":     "TodoComment",
                "line":     i,
                "severity": "info",
                "message":  f"Unresolved comment: {line.strip()}"
            })
    return bugs


# ── Generic checks for Java / C++ ─────────────────────────────────────────────

def _analyze_generic(code: str, language: str) -> list:
    """
    Basic regex-based checks for Java and C++.
    Full AST support for these languages will be added in Phase 2.
    """
    bugs = []
    lines = code.splitlines()

    for i, line in enumerate(lines, start=1):
        stripped = line.strip()

        if language == "java":
            # == on strings
            if re.search(r'"[^"]*"\s*==\s*|==\s*"[^"]*"', line):
                bugs.append({
                    "type":     "StringEqualityJava",
                    "line":     i,
                    "severity": "high",
                    "message":  "Use .equals() to compare strings in Java, not '=='."
                })
            # Catching raw Exception
            if re.search(r"catch\s*\(\s*Exception\s+", line):
                bugs.append({
                    "type":     "CatchAllException",
                    "line":     i,
                    "severity": "medium",
                    "message":  "Catching base Exception is too broad. Use a specific exception type."
                })

        if language in ("c++", "cpp"):
            # using namespace std in headers
            if re.search(r"using namespace std", line):
                bugs.append({
                    "type":     "UsingNamespaceStd",
                    "line":     i,
                    "severity": "low",
                    "message":  "'using namespace std' in global scope can cause name conflicts."
                })
            # naked new without delete (very basic heuristic)
            if re.search(r"\bnew\b", line) and "delete" not in code:
                bugs.append({
                    "type":     "PotentialMemoryLeak",
                    "line":     i,
                    "severity": "high",
                    "message":  "'new' used but no 'delete' found in this snippet — potential memory leak."
                })

        # Common across all languages
        if re.search(r"\b(TODO|FIXME|HACK)\b", line, re.IGNORECASE):
            bugs.append({
                "type": "TodoComment", "line": i,
                "severity": "info", "message": f"Unresolved comment: {stripped}"
            })

        if language == "c":
            if re.search(r'\bmalloc\b',line)  and 'free' not in code:
                bugs.append({
                    "type":     "MemoryLeak","line":     i,
                    "severity": "high",
                    "message":  "'malloc() used but free() not found- memory leak possible."
                })
            if re.search(r'gets\s*\(',line):
                bugs.append({
                    "type":     "UnsafeFunction","line":     i,
                    "severity": "high",
                    "message":  "gets() is unsafe and removed in C11.. Use fgets() instead."
                })

    return bugs


# ── Summary builder ────────────────────────────────────────────────────────────

def _build_summary(bugs: list) -> str:
    if not bugs:
        return "No issues detected. Code looks clean!"
    high   = sum(1 for b in bugs if b["severity"] == "high")
    medium = sum(1 for b in bugs if b["severity"] == "medium")
    low    = sum(1 for b in bugs if b["severity"] == "low")
    parts  = []
    if high:   parts.append(f"{high} high-severity")
    if medium: parts.append(f"{medium} medium-severity")
    if low:    parts.append(f"{low} low-severity")
    return f"Found {len(bugs)} issue(s): {', '.join(parts)}."
