import os
import ast
import sys

def run_validation():
    print("Starting Dependency Validation...")
    
    local_files = {}
    for root, _, files in os.walk("app"):
        for file in files:
            if file.endswith(".py"):
                path = os.path.join(root, file)
                mod = path.replace(".py", "").replace(os.sep, ".")
                if mod.endswith(".__init__"):
                    mod = mod[:-9]
                if not mod:
                    mod = "app"
                local_files[mod] = path

    syntax_errors = []
    imports_map = {}
    external_imports = set()

    for mod_name, file_path in local_files.items():
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                tree = ast.parse(f.read(), filename=file_path)
        except SyntaxError as e:
            syntax_errors.append(f"{file_path}: {e}")
            continue
            
        mod_imports = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for n in node.names:
                    mod_imports.add(n.name)
            elif isinstance(node, ast.ImportFrom):
                if node.module:
                    if node.level > 0:
                        parts = mod_name.split('.')
                        base = ".".join(parts[:-node.level])
                        if base:
                            mod_imports.add(f"{base}.{node.module}")
                        else:
                            mod_imports.add(node.module)
                    else:
                        mod_imports.add(node.module)
        imports_map[mod_name] = mod_imports
        
    missing_imports = []
    for mod, imps in imports_map.items():
        for imp in imps:
            if imp.startswith("app"):
                parts = imp.split('.')
                found = False
                for i in range(len(parts), 0, -1):
                    sub_mod = ".".join(parts[:i])
                    if sub_mod in local_files:
                        found = True
                        break
                if not found:
                    missing_imports.append(f"{mod} imports missing module '{imp}'")
            else:
                external_imports.add(imp.split('.')[0])

    cycles = []
    visited = set()
    stack = set()
    
    def dfs(node, path):
        visited.add(node)
        stack.add(node)
        path.append(node)
        
        for imp in imports_map.get(node, []):
            if imp.startswith("app"):
                parts = imp.split('.')
                resolved_mod = None
                for i in range(len(parts), 0, -1):
                    sub_mod = ".".join(parts[:i])
                    if sub_mod in local_files:
                        resolved_mod = sub_mod
                        break
                if resolved_mod:
                    if resolved_mod in stack:
                        idx = path.index(resolved_mod)
                        cycle = path[idx:] + [resolved_mod]
                        if len(cycle) > 2:
                            cycles.append(" -> ".join(cycle))
                    elif resolved_mod not in visited:
                        dfs(resolved_mod, path)
                        
        stack.remove(node)
        path.pop()

    for mod in imports_map:
        if mod not in visited:
            dfs(mod, [])

    print("\n--- SYNTAX ERRORS ---")
    if not syntax_errors:
        print("None found.")
    else:
        for e in syntax_errors:
            print("ERROR:", e)
            
    print("\n--- MISSING IMPORTS ---")
    if not missing_imports:
        print("None found.")
    else:
        for m in missing_imports:
            print("ERROR:", m)

    print("\n--- CIRCULAR IMPORTS ---")
    if not cycles:
        print("None found.")
    else:
        for c in cycles:
            print("ERROR: Cycle:", c)
            
    print("\n--- EXTERNAL DEPENDENCIES DETECTED ---")
    print(", ".join(sorted(list(external_imports))))

if __name__ == "__main__":
    run_validation()
