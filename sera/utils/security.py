"""Security helpers: headers, rate limiting, safe calculator."""
import ast, operator, time
from collections import defaultdict, deque

CSP = ("default-src 'self'; img-src 'self' data: https://image.pollinations.ai; "
       "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
       "font-src https://fonts.gstatic.com; script-src 'self' 'unsafe-inline'; connect-src 'self'")

def apply_security_headers(r):
    r.headers["X-Content-Type-Options"] = "nosniff"
    r.headers["X-Frame-Options"] = "DENY"
    r.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    r.headers["Permissions-Policy"] = "microphone=(self), camera=(), geolocation=()"
    r.headers["Content-Security-Policy"] = CSP
    return r

class RateLimiter:
    def __init__(self, limit=30, window=60):
        self.limit, self.window, self._hits = limit, window, defaultdict(deque)
    def ok(self, ip):
        now = time.time(); q = self._hits[ip]
        while q and q[0] < now - self.window:
            q.popleft()
        if len(q) >= self.limit:
            return False
        q.append(now); return True

_OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul,
        ast.Div: operator.truediv, ast.Pow: operator.pow, ast.Mod: operator.mod,
        ast.FloorDiv: operator.floordiv}

def safe_calc(expr):
    """AST calculator (no eval) with exponent/result DoS guards."""
    def ev(n):
        if isinstance(n, ast.Expression): return ev(n.body)
        if isinstance(n, ast.Constant) and isinstance(n.value, (int, float)): return n.value
        if isinstance(n, ast.BinOp) and type(n.op) in _OPS:
            a, b = ev(n.left), ev(n.right)
            if isinstance(n.op, ast.Pow) and (abs(b) > 12 or abs(a) > 10**6):
                raise ValueError("too large")
            r = _OPS[type(n.op)](a, b)
            if abs(r) > 10**15: raise ValueError("too large")
            return r
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub): return -ev(n.operand)
        raise ValueError
    return ev(ast.parse(expr, mode="eval"))
