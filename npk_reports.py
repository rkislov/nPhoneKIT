"""Small interpreter for Python report functions over plain text inputs.

Never import user files. Only scalar data and split results enter expressions.
"""
import ast
import operator


BINARY = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
          ast.Div: operator.truediv, ast.FloorDiv: operator.floordiv}
COMPARE = {ast.Eq: operator.eq, ast.NotEq: operator.ne, ast.Lt: operator.lt,
           ast.LtE: operator.le, ast.Gt: operator.gt, ast.GtE: operator.ge,
           ast.In: lambda a, b: a in b, ast.NotIn: lambda a, b: a not in b}
FUNCTIONS = {"int": int, "float": float, "str": str, "round": round, "len": len,
             "abs": abs, "min": min, "max": max}
METHODS = {"strip": str.strip, "lower": str.lower, "upper": str.upper,
           "startswith": str.startswith, "endswith": str.endswith,
           "split": str.split, "splitlines": str.splitlines}


def error(node, message):
    raise ValueError(f"Line {node.lineno}: {message}")


def validate(body):
    allowed = (ast.Assign, ast.If, ast.Return, ast.Name, ast.Load, ast.Store,
               ast.Constant, ast.BinOp, ast.UnaryOp, ast.USub, ast.Compare,
               ast.IfExp, ast.Call, ast.Subscript, ast.JoinedStr, ast.FormattedValue,
               ast.Attribute, *BINARY, *COMPARE)
    for statement in body:
        for node in ast.walk(statement):
            if isinstance(node, ast.Assign):
                if len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
                    error(node, "Assign to one local name")
            elif isinstance(node, ast.Constant):
                if type(node.value) not in (str, int, float, bool):
                    error(node, "Expected text or a number")
            elif isinstance(node, ast.Call):
                fn = node.func
                if not ((isinstance(fn, ast.Name) and fn.id in FUNCTIONS)
                        or (isinstance(fn, ast.Attribute) and fn.attr in METHODS)):
                    error(node, "Unsupported function")
                if node.keywords or len(node.args) > 3:
                    error(node, "Expected up to three positional arguments")
            elif isinstance(node, ast.Attribute):
                if node.attr not in METHODS:
                    error(node, "Unsupported method")
            elif isinstance(node, ast.Compare) and len(node.ops) != 1:
                error(node, "Use a single comparison")
            elif isinstance(node, ast.FormattedValue) and (node.format_spec or node.conversion != -1):
                error(node, "Only plain f-string fields are supported")
            elif isinstance(node, ast.Return) and node.value is None:
                error(node, "Return a value")
            elif not isinstance(node, allowed):
                error(statement, f"Unsupported syntax: {type(node).__name__}")


def parse(source):
    tree = ast.parse(source)
    if sum(1 for _ in ast.walk(tree)) > 512:
        raise ValueError("Report exceeds 512 syntax nodes")
    metadata, buttons, reports = {}, [], {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1:
            target = node.targets[0]
            if (not isinstance(target, ast.Name) or target.id not in {"API", "ADDON_ID", "TAB"}
                    or target.id in metadata or not isinstance(node.value, ast.Constant)):
                error(node, "Expected API, ADDON_ID or TAB once each")
            metadata[target.id] = node.value.value
            continue
        if not isinstance(node, ast.FunctionDef):
            error(node, "Only metadata and report functions are supported")
        args = node.args
        if (node.decorator_list or node.returns or getattr(node, "type_params", None)
                or args.defaults or args.posonlyargs or args.kwonlyargs or args.vararg
                or args.kwarg or any(a.annotation for a in args.args)):
            error(node, "Use a plain function with named inputs")
        label = ast.get_docstring(node)
        steps = [arg.arg for arg in args.args]
        if not label or node.name in reports or len(set(steps)) != len(steps):
            error(node, "Expected a button docstring and unique names")
        body = node.body[1:]
        if not body or not isinstance(body[-1], ast.Return):
            error(node, "Finish with return")
        validate(body)
        buttons.append({"label": label, "steps": steps})
        reports[node.name] = body
    data = {"api": metadata.get("API"), "id": metadata.get("ADDON_ID"),
            "tab": metadata.get("TAB"), "buttons": buttons}
    return data, tuple(reports.values())


def bounded(value):
    if isinstance(value, (str, list)) and len(value) > 65536:
        raise ValueError("Report value too long")
    if type(value) is int and value.bit_length() > 256:
        raise ValueError("Report integer too large")
    return value


def evaluate(node, env):
    def read(child):
        return bounded(evaluate(child, env))

    if isinstance(node, ast.Constant):
        return node.value
    if isinstance(node, ast.Name):
        if node.id not in env:
            error(node, f"Unknown value {node.id}")
        return env[node.id]
    if isinstance(node, ast.UnaryOp):
        return -read(node.operand)
    if isinstance(node, ast.BinOp):
        a, b = read(node.left), read(node.right)
        if isinstance(node.op, ast.Add) and isinstance(a, str) and isinstance(b, str):
            return a + b
        if not all(type(v) in (float, int) for v in (a, b)):
            error(node, "Expected numeric operands")
        return BINARY[type(node.op)](a, b)
    if isinstance(node, ast.Compare):
        return COMPARE[type(node.ops[0])](read(node.left), read(node.comparators[0]))
    if isinstance(node, ast.IfExp):
        return read(node.body if read(node.test) else node.orelse)
    if isinstance(node, ast.Subscript):
        return read(node.value)[read(node.slice)]
    if isinstance(node, ast.JoinedStr):
        return "".join(str(read(part)) for part in node.values)
    if isinstance(node, ast.FormattedValue):
        return read(node.value)
    if isinstance(node, ast.Call):
        args = [read(a) for a in node.args]
        if isinstance(node.func, ast.Name):
            return FUNCTIONS[node.func.id](*args)
        return METHODS[node.func.attr](read(node.func.value), *args)
    error(node, "Unsupported expression")


def render(body, inputs):
    env = {name: bounded(value) for name, value in inputs.items()}

    def block(statements):
        for node in statements:
            if isinstance(node, ast.Assign):
                env[node.targets[0].id] = bounded(evaluate(node.value, env))
            elif isinstance(node, ast.Return):
                return bounded(str(evaluate(node.value, env)))
            elif isinstance(node, ast.If):
                result = block(node.body if evaluate(node.test, env) else node.orelse)
                if result is not None:
                    return result

    return block(body)
