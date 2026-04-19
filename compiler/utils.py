"""
MemeLang AST → JSON Utility
Converts the AST into a JSON-serializable dict for React Flow visualization.
"""

from .ast_nodes import *


# Node colors by type (for React Flow visualization)
NODE_COLORS = {
    "Program": "#6366f1",         # Indigo
    "VarDeclaration": "#22c55e",  # Green
    "ConstDeclaration": "#14b8a6",# Teal
    "Assignment": "#3b82f6",      # Blue
    "AugmentedAssign": "#3b82f6", # Blue
    "BinaryOp": "#f59e0b",       # Amber
    "UnaryOp": "#f97316",        # Orange
    "IfStatement": "#ef4444",    # Red
    "ElifBranch": "#ec4899",     # Pink
    "WhileLoop": "#8b5cf6",      # Purple
    "ForLoop": "#7c3aed",        # Violet
    "BreakStatement": "#f43f5e", # Rose
    "ContinueStatement": "#fb923c",# Orange
    "PassStatement": "#71717a",  # Gray
    "FunctionDecl": "#06b6d4",   # Cyan
    "FunctionCall": "#0ea5e9",   # Sky
    "ReturnStatement": "#a855f7",# Purple
    "MainCharacterBlock": "#7c3aed", # Violet
    "YapCall": "#eab308",        # Yellow
    "SkillIssue": "#dc2626",     # Red
    "GGStatement": "#10b981",    # Emerald
    "ImportStatement": "#a855f7",# Purple
    "TryCatchStatement": "#8b5cf6", # Purple
    "AssertStatement": "#22c55e",# Green
    "IncrementStatement": "#06b6d4", # Cyan
    "DecrementStatement": "#f97316", # Orange
    "BussinCall": "#eab308",     # Yellow
    "DeluluCall": "#ec4899",     # Pink
    "DictLiteral": "#14b8a6",    # Teal
    "DictAccess": "#0ea5e9",     # Sky
    "PipeExpression": "#7c3aed", # Violet
    "NumberLiteral": "#64748b",  # Slate
    "StringLiteral": "#64748b",  # Slate
    "BooleanLiteral": "#64748b", # Slate
    "NullLiteral": "#64748b",    # Slate
    "Identifier": "#64748b",     # Slate
    "ArrayLiteral": "#64748b",   # Slate
    "IndexAccess": "#64748b",    # Slate
}

# Labels for node types
NODE_LABELS = {
    "Program": "📦 Program",
    "VarDeclaration": "📝 lowkey (var)",
    "ConstDeclaration": "🔒 lockedIn (const)",
    "Assignment": "📝 assign",
    "AugmentedAssign": "📝 lowkey lowkey (+=)",
    "BinaryOp": "⚙️ operation",
    "UnaryOp": "⚙️ unary",
    "IfStatement": "🔍 vibeCheck (if)",
    "ElifBranch": "🔍 nahBut (elif)",
    "WhileLoop": "🍳 letHimCook (while)",
    "ForLoop": "🔢 ratio (for)",
    "BreakStatement": "💅 slay (break)",
    "ContinueStatement": "⏭️ periodt (continue)",
    "PassStatement": "😐 mid (pass)",
    "FunctionDecl": "🚀 mission (func)",
    "FunctionCall": "📞 call",
    "ReturnStatement": "↩️ itIsWhatItIs (return)",
    "MainCharacterBlock": "🏆 main character",
    "YapCall": "📢 yap (print)",
    "SkillIssue": "💀 skillIssue (throw)",
    "GGStatement": "🎮 gg (exit)",
    "ImportStatement": "📐 rizz (import)",
    "TryCatchStatement": "🛡️ caught/fumbled (try/catch)",
    "AssertStatement": "✅ noCap (assert)",
    "IncrementStatement": "📈 sheesh (++)",
    "DecrementStatement": "📉 ratiod (--)",
    "BussinCall": "🔥 bussin (interpolation)",
    "DeluluCall": "🎲 delulu (random)",
    "DictLiteral": "📦 based (dict)",
    "DictAccess": "🔑 slaps (dict.get)",
    "PipeExpression": "🔗 ate (pipe)",
    "NumberLiteral": "🔢 number",
    "StringLiteral": "📜 string",
    "BooleanLiteral": "✅ boolean",
    "NullLiteral": "👻 ghosted",
    "Identifier": "📌 identifier",
    "ArrayLiteral": "📋 array",
    "IndexAccess": "🔎 index",
}


def ast_to_json(node, parent_id=None, counter=None):
    """
    Convert an AST node into a React Flow compatible JSON structure.
    Returns: { nodes: [...], edges: [...] }
    """
    if counter is None:
        counter = {"id": 0}

    nodes = []
    edges = []

    node_type = type(node).__name__
    node_id = f"node_{counter['id']}"
    counter['id'] += 1

    # Build the node label
    label = NODE_LABELS.get(node_type, node_type)
    detail = _get_node_detail(node)
    if detail:
        label += f"\n{detail}"

    # Create the node object
    flow_node = {
        "id": node_id,
        "type": "custom",
        "data": {
            "label": label,
            "nodeType": node_type,
            "color": NODE_COLORS.get(node_type, "#64748b"),
            "detail": detail,
            "line": getattr(node, 'line', 0),
        },
        "position": {"x": 0, "y": 0},  # Layout calculated on frontend
    }
    nodes.append(flow_node)

    # Create edge from parent
    if parent_id:
        edges.append({
            "id": f"edge_{parent_id}_{node_id}",
            "source": parent_id,
            "target": node_id,
            "animated": True,
        })

    # Recursively process children
    children = _get_children(node)
    for child in children:
        if child is not None:
            child_nodes, child_edges = ast_to_json(child, node_id, counter)
            nodes.extend(child_nodes)
            edges.extend(child_edges)

    return nodes, edges


def _get_node_detail(node):
    """Get human-readable detail for a node."""
    if isinstance(node, NumberLiteral):
        return str(node.value)
    if isinstance(node, StringLiteral):
        return f'"{node.value}"'
    if isinstance(node, BooleanLiteral):
        return "fr" if node.value else "cap"
    if isinstance(node, NullLiteral):
        return "ghosted"
    if isinstance(node, Identifier):
        return node.name
    if isinstance(node, VarDeclaration):
        return node.name
    if isinstance(node, ConstDeclaration):
        return node.name
    if isinstance(node, Assignment):
        return node.name
    if isinstance(node, AugmentedAssign):
        return f"{node.name} {node.op}="
    if isinstance(node, BinaryOp):
        return node.op
    if isinstance(node, UnaryOp):
        return node.op
    if isinstance(node, FunctionDecl):
        params = ", ".join(node.params)
        return f"{node.name}({params})"
    if isinstance(node, FunctionCall):
        return f"{node.name}()"
    if isinstance(node, ForLoop):
        return f"{node.var_name} in range()"
    if isinstance(node, ImportStatement):
        return f"rizz {node.module_name}"
    if isinstance(node, IncrementStatement):
        return f"sheesh {node.name}"
    if isinstance(node, DecrementStatement):
        return f"ratiod {node.name}"
    if isinstance(node, PipeExpression):
        return f"ate {node.func_name}"
    if isinstance(node, DictAccess):
        return "slaps"
    if isinstance(node, BussinCall):
        return "bussin()"
    if isinstance(node, DeluluCall):
        return "delulu()"
    if isinstance(node, AssertStatement):
        return "noCap"
    return ""


def _get_children(node):
    """Get all child nodes of a given AST node."""
    children = []

    if isinstance(node, Program):
        children.extend(node.body)
    elif isinstance(node, VarDeclaration):
        if node.value:
            children.append(node.value)
    elif isinstance(node, ConstDeclaration):
        if node.value:
            children.append(node.value)
    elif isinstance(node, Assignment):
        if node.value:
            children.append(node.value)
    elif isinstance(node, AugmentedAssign):
        if node.value:
            children.append(node.value)
    elif isinstance(node, BinaryOp):
        children.extend([node.left, node.right])
    elif isinstance(node, UnaryOp):
        children.append(node.operand)
    elif isinstance(node, IfStatement):
        children.append(node.condition)
        children.extend(node.body)
        children.extend(node.elif_branches)
        children.extend(node.else_body)
    elif isinstance(node, ElifBranch):
        children.append(node.condition)
        children.extend(node.body)
    elif isinstance(node, WhileLoop):
        children.append(node.condition)
        children.extend(node.body)
    elif isinstance(node, ForLoop):
        children.append(node.start)
        children.append(node.end)
        children.extend(node.body)
    elif isinstance(node, FunctionDecl):
        children.extend(node.body)
    elif isinstance(node, FunctionCall):
        children.extend(node.args)
    elif isinstance(node, ReturnStatement):
        if node.value:
            children.append(node.value)
    elif isinstance(node, YapCall):
        children.extend(node.args)
    elif isinstance(node, SkillIssue):
        if node.message:
            children.append(node.message)
    elif isinstance(node, ArrayLiteral):
        children.extend(node.elements)
    elif isinstance(node, IndexAccess):
        children.extend([node.obj, node.index])
    elif isinstance(node, TryCatchStatement):
        children.extend(node.try_body)
        children.extend(node.catch_body)
    elif isinstance(node, AssertStatement):
        children.append(node.condition)
        if node.message:
            children.append(node.message)
    elif isinstance(node, MainCharacterBlock):
        children.extend(node.body)
    elif isinstance(node, BussinCall):
        if node.template:
            children.append(node.template)
    elif isinstance(node, DeluluCall):
        if node.min_val:
            children.append(node.min_val)
        if node.max_val:
            children.append(node.max_val)
    elif isinstance(node, DictLiteral):
        for k, v in node.pairs:
            children.append(k)
            children.append(v)
    elif isinstance(node, DictAccess):
        children.append(node.obj)
        children.append(node.key)
    elif isinstance(node, PipeExpression):
        if node.value:
            children.append(node.value)
    elif isinstance(node, ImportStatement):
        pass  # No children
    elif isinstance(node, IncrementStatement):
        pass  # No children
    elif isinstance(node, DecrementStatement):
        pass  # No children
    elif isinstance(node, BreakStatement):
        pass  # No children
    elif isinstance(node, ContinueStatement):
        pass  # No children
    elif isinstance(node, PassStatement):
        pass  # No children

    return children


def ast_to_react_flow(ast):
    """
    Convert an AST into a complete React Flow data structure.
    Returns a dict: { "nodes": [...], "edges": [...] }
    """
    nodes, edges = ast_to_json(ast)

    # Auto-layout: simple tree layout (will be improved by dagre on frontend)
    _layout_tree(nodes, edges)

    return {"nodes": nodes, "edges": edges}


def _layout_tree(nodes, edges):
    """Simple top-down tree layout for initial positioning."""
    if not nodes:
        return

    # Build adjacency from edges
    children_map = {}
    for edge in edges:
        src = edge["source"]
        if src not in children_map:
            children_map[src] = []
        children_map[src].append(edge["target"])

    # BFS to assign positions
    root = nodes[0]["id"]
    node_map = {n["id"]: n for n in nodes}
    queue = [(root, 0, 0)]  # (node_id, level, position_index)
    level_counts = {}

    while queue:
        nid, level, pos = queue.pop(0)
        if level not in level_counts:
            level_counts[level] = 0

        node_map[nid]["position"] = {
            "x": level_counts[level] * 250,
            "y": level * 120,
        }
        level_counts[level] += 1

        for child_id in children_map.get(nid, []):
            queue.append((child_id, level + 1, level_counts.get(level + 1, 0)))


# ─── Graphviz DOT Export ────────────────────────────────────
def ast_to_graphviz(node, counter=None):
    """
    Convert an AST into a Graphviz DOT string for visualization.
    Returns a DOT format string that can be rendered by graphviz.
    """
    if counter is None:
        counter = {"id": 0}

    lines = []
    if counter["id"] == 0:
        lines.append('digraph AST {')
        lines.append('  bgcolor="transparent";')
        lines.append('  node [shape=box, style="filled,rounded", fontname="Segoe UI", fontsize=11, margin="0.2,0.1"];')
        lines.append('  edge [color="#64748b", penwidth=1.5, arrowsize=0.8];')
        lines.append('  rankdir=TB;')
        lines.append('  nodesep=0.5;')
        lines.append('  ranksep=0.6;')

    node_type = type(node).__name__
    node_id = f"n{counter['id']}"
    counter['id'] += 1

    label = NODE_LABELS.get(node_type, node_type)
    detail = _get_node_detail(node)
    if detail:
        # Escape quotes in detail for DOT
        detail = detail.replace('"', '\\"')
        label = f"{label}\\n{detail}"

    color = NODE_COLORS.get(node_type, "#64748b")
    font_color = "#ffffff"

    lines.append(f'  {node_id} [label="{label}", fillcolor="{color}", fontcolor="{font_color}"];')

    children = _get_children(node)
    for child in children:
        if child is not None:
            child_id = f"n{counter['id']}"
            child_lines = ast_to_graphviz(child, counter)
            lines.extend(child_lines.split('\n') if isinstance(child_lines, str) else [])
            lines.append(f'  {node_id} -> {child_id};')

    if counter["id"] > 1 and node_type == "Program":
        lines.append('}')
        return '\n'.join(lines)

    return '\n'.join(lines)


def ast_to_dot(ast):
    """
    High-level function: Convert AST to a complete DOT string.
    """
    try:
        dot = ast_to_graphviz(ast)
        if not dot.strip().endswith('}'):
            dot += '\n}'
        return dot
    except Exception:
        return 'digraph AST { error [label="AST generation failed", fillcolor="#ef4444", fontcolor="#ffffff", style="filled,rounded"]; }'
