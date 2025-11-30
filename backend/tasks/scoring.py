from datetime import date, datetime
from typing import List, Dict, Any, Hashable
from collections import deque, defaultdict

TaskId = Hashable

def parse_due_date(value):
    if not value:
        return None
    if isinstance(value, date):
        return value
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, str):
        try:
            return datetime.fromisoformat(value).date()
        except ValueError:
            return None
    return None


def days_until_due(due_date):
    d = parse_due_date(due_date)
    if d is None:
        return None
    today = date.today()
    return (d - today).days


def compute_urgency_score(due_date) -> float:
    """
    Higher score = more urgent.
    Past due gets extra boost.
    """
    d = days_until_due(due_date)
    if d is None:
        return 0.3 

    if d < 0:
        return min(1.2, 1.0 + abs(d) * 0.05)
    if d == 0:
        return 1.0
    if d <= 3:
        return 0.8
    if d <= 7:
        return 0.6
    if d <= 14:
        return 0.4
    return 0.2


def compute_importance_score(importance: int | None) -> float:
    """
    Normalize 1-10 importance to 0.1-1.0.
    """
    if importance is None:
        return 0.5
    importance = max(1, min(int(importance), 10))
    return importance / 10.0


def compute_effort_score(estimated_hours) -> float:
    """
    Lower effort = higher score (quick win).
    """
    if estimated_hours is None or estimated_hours <= 0:
        return 0.7  
    return 1.0 / (1.0 + float(estimated_hours))


def build_dependency_graph(tasks: List[Dict[str, Any]]) -> Dict[TaskId, List[TaskId]]:
    graph: Dict[TaskId, List[TaskId]] = {}
    for t in tasks:
        tid = t["id"]
        deps = t.get("dependencies") or []
        graph[tid] = list(deps)
    return graph


def detect_cycles(graph: Dict[TaskId, List[TaskId]]) -> list[list[TaskId]]:
    """
    Detect circular dependencies using DFS.
    """
    visited = set()
    stack = set()
    cycles: list[list[TaskId]] = []

    def dfs(node, path):
        if node in stack:
            if node in path:
                idx = path.index(node)
                cycles.append(path[idx:] + [node])
            return
        if node in visited:
            return
        visited.add(node)
        stack.add(node)
        for nei in graph.get(node, []):
            dfs(nei, path + [nei])
        stack.remove(node)

    for n in list(graph.keys()):
        if n not in visited:
            dfs(n, [n])
    return cycles


def compute_dependency_influence(graph: Dict[TaskId, List[TaskId]]) -> Dict[TaskId, int]:
    """
    For each task, count how many other tasks are (directly or indirectly) blocked by it.
    """
    rev = defaultdict(list)
    for a, deps in graph.items():
        for b in deps:
            rev[b].append(a)

    influence: Dict[TaskId, int] = {}
    for node in graph.keys():
        seen = set()
        q = deque(rev[node])
        while q:
            cur = q.popleft()
            if cur in seen:
                continue
            seen.add(cur)
            for nxt in rev[cur]:
                if nxt not in seen:
                    q.append(nxt)
        influence[node] = len(seen)
    return influence


def normalize_dependency_score(influence: Dict[TaskId, int]) -> Dict[TaskId, float]:
    if not influence:
        return {}
    max_inf = max(influence.values()) or 1
    return {k: v / max_inf for k, v in influence.items()}


def build_explanation(task, comp, overdue: bool, in_cycle: bool) -> str:
    parts = []

    if overdue:
        parts.append("Past due, so urgency is boosted.")
    else:
        if comp["urgency"] >= 0.8:
            parts.append("Due very soon.")
        elif comp["urgency"] <= 0.3:
            parts.append("Deadline is relatively far.")

    if comp["importance"] >= 0.8:
        parts.append("Marked as very important.")
    elif comp["importance"] <= 0.3:
        parts.append("Marked as low importance.")

    if comp["effort"] >= 0.5:
        parts.append("Estimated as a quick win.")
    elif comp["effort"] <= 0.2:
        parts.append("High effort task.")

    if comp["dependencies"] > 0:
        parts.append("Unblocks multiple other tasks.")

    if in_cycle:
        parts.append("Warning: part of a circular dependency.")

    if not parts:
        return "This task has a balanced mix of urgency, importance and effort."

    return " ".join(parts)


def compute_scores(tasks: List[Dict[str, Any]], strategy: str = "smart_balance") -> List[Dict[str, Any]]:
    for t in tasks:
        t["due_date"] = parse_due_date(t.get("due_date"))

    graph = build_dependency_graph(tasks)
    cycles = detect_cycles(graph)
    cycle_nodes = {n for cyc in cycles for n in cyc}

    influence_raw = compute_dependency_influence(graph)
    dep_score_map = normalize_dependency_score(influence_raw)

    enriched: List[Dict[str, Any]] = []

    for t in tasks:
        tid = t["id"]
        urg = compute_urgency_score(t.get("due_date"))
        imp = compute_importance_score(t.get("importance"))
        eff = compute_effort_score(t.get("estimated_hours"))
        dep = dep_score_map.get(tid, 0.0)

        components = {
            "urgency": urg,
            "importance": imp,
            "effort": eff,
            "dependencies": dep,
        }

        if strategy == "fastest_wins":
            w = {"urgency": 0.2, "importance": 0.2, "effort": 0.5, "dependencies": 0.1}
        elif strategy == "high_impact":
            w = {"urgency": 0.2, "importance": 0.6, "effort": 0.1, "dependencies": 0.1}
        elif strategy == "deadline_driven":
            w = {"urgency": 0.6, "importance": 0.2, "effort": 0.1, "dependencies": 0.1}
        else: 
            w = {"urgency": 0.35, "importance": 0.35, "effort": 0.15, "dependencies": 0.15}

        score = sum(components[k] * w[k] for k in components)

        overdue = False
        d = days_until_due(t.get("due_date"))
        if d is not None and d < 0:
            overdue = True
            score += 0.2  

        in_cycle = tid in cycle_nodes
        if in_cycle:
            score -= 0.3  

        explanation = build_explanation(t, components, overdue, in_cycle)

        enriched.append({
            **t,
            "score": round(score, 3),
            "components": components,
            "explanation": explanation,
        })

    enriched.sort(key=lambda x: x["score"], reverse=True)
    return enriched
