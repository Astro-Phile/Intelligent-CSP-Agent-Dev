import copy
from collections import defaultdict, deque

class CSPAgent:

    def __init__(self, initial_state):
        self.adj = defaultdict(set)
        self.colors = {}
        self.domains = defaultdict(list)
        self.available_colors = sorted(initial_state['available_colors'])
        self.pre_colored = set()
        self.assigned_by_agent = {}
        self.current_node = initial_state['current_node']
        self.visited = set()
        self.color_assignment_order = []
        self.retreat_plan = None

    def _update_with_visible(self, visible_state, is_initial=False):
        graph = visible_state['visible_graph']
        node_colors = visible_state['node_colors']
        structure_changed = False

        for node in graph['nodes']:
            if node not in self.colors:
                self.colors[node] = None
                self.domains[node] = list(self.available_colors)
                structure_changed = True
        for u, v in graph['edges']:
            if v not in self.adj[u]:
                self.adj[u].add(v)
                self.adj[v].add(u)
                structure_changed = True

        for node, color in node_colors.items():
            if color is not None:
                if node not in self.assigned_by_agent:
                    self.pre_colored.add(node)
                if self.colors[node] != color:
                    self.colors[node] = color
                    if self.domains[node] != [color]:
                        self.domains[node] = [color]
                        self._ac3(queue=[(neighbor, node) for neighbor in self.adj[node]])

        if structure_changed:
            self._ac3()

    def get_next_move(self, visible_state):
        self._update_with_visible(visible_state)
        self.current_node = visible_state['current_node']
        self.visited.add(self.current_node)

        # Priority 1: Execute a retreat plan if one is active.
        if self.retreat_plan:
            target = self.retreat_plan['target']
            if self.current_node == target:
                return {'action': 'move', 'node': self.current_node}
            else:
                path = self._find_path(self.current_node, target)
                return {'action': 'move', 'node': path[1] if path and len(path) > 1 else self.current_node}
        
        # Priority 2: If there are uncolored nodes visible, move to the best one.
        visible_uncolored = [n for n in visible_state['visible_graph']['nodes'] if self.colors.get(n) is None]
        if visible_uncolored:
            return self._choose_best_visible_move(visible_uncolored)

        # Priority 3: If trapped, find a path to the closest known uncolored node.
        global_uncolored = [n for n, c in self.colors.items() if c is None]
        if global_uncolored:
            closest_target_path = None
            shortest_path_len = float('inf')
            
            for target in global_uncolored:
                path = self._find_path(self.current_node, target)
                if path and len(path) < shortest_path_len:
                    shortest_path_len = len(path)
                    closest_target_path = path
            
            if closest_target_path and len(closest_target_path) > 1:
                return {'action': 'move', 'node': closest_target_path[1]}

        # Fallback: All known nodes are colored. Explore neighbors to find more of the graph.
        return self._choose_best_visible_move(visible_state['visible_graph']['nodes'])

    def _choose_best_visible_move(self, candidates):
        best_move_node = self.current_node
        best_move_score = -1.0
        
        for target_node in sorted(list(set(candidates))):
            temp_colors = self.colors.copy()
            temp_domains = {k: v[:] for k, v in self.domains.items()}
            solution, _ = self._solve_with_backtracking(target_node, temp_colors, temp_domains)
            
            score = 0.0
            if solution:
                score = len(temp_domains.get(target_node, []))
                if target_node not in self.visited: score += 1.0
                unseen_neighbors = len([n for n in self.adj.get(target_node, []) if n not in self.colors])
                score += unseen_neighbors * 0.1
            if score > best_move_score:
                best_move_score = score
                best_move_node = target_node
        return {'action': 'move', 'node': best_move_node}

    def get_color_for_node(self, node_to_color, visible_state):
        self._update_with_visible(visible_state)
        self.current_node = node_to_color

        if self.retreat_plan and self.current_node == self.retreat_plan['target']:
            bad_color = self.retreat_plan['bad_color']
            temp_domains = {k: v[:] for k, v in self.domains.items()}
            if bad_color in temp_domains.get(self.current_node, []):
                temp_domains[self.current_node].remove(bad_color)
            
            solution, chosen_color = self._solve_with_backtracking(self.current_node, self.colors, temp_domains)

            if not solution:
                domain = temp_domains.get(self.current_node, [])
                chosen_color = domain[0] if domain else self.available_colors[0]
            
            self.retreat_plan = None
        else:
            solution, chosen_color = self._solve_with_backtracking(node_to_color, self.colors, self.domains)
            if not solution:
                self._initiate_retreat(node_to_color)
                domain = self.domains.get(node_to_color, [])
                chosen_color = domain[0] if domain else self.available_colors[0]

        self.colors[node_to_color] = chosen_color
        self.domains[node_to_color] = [chosen_color]
        if node_to_color not in self.pre_colored:
            self.assigned_by_agent[node_to_color] = chosen_color
            if node_to_color in self.color_assignment_order: self.color_assignment_order.remove(node_to_color)
            self.color_assignment_order.append(node_to_color)
        
        self._ac3(queue=[(neighbor, node_to_color) for neighbor in self.adj[node_to_color]])
        return {'action': 'color', 'node': node_to_color, 'color': chosen_color}

    def _initiate_retreat(self, dead_end_node):
        # Smarter Retreat: Find the entire component of the problem area.
        problem_component, _ = self._get_connected_component(dead_end_node, self.colors)
        
        # Find the most recent decision that is a neighbor to ANY node in the unsolvable area.
        for culprit_node in reversed(self.color_assignment_order):
            is_neighbor_to_problem = any(neighbor in problem_component for neighbor in self.adj.get(culprit_node, []))
            if is_neighbor_to_problem:
                self.retreat_plan = {
                    'target': culprit_node,
                    'bad_color': self.colors[culprit_node]
                }
                print(f"!!! DEAD END DETECTED at '{dead_end_node}'. Retreating to '{culprit_node}' to change color '{self.colors[culprit_node]}'.")
                return
    
    def _find_path(self, start, end):
        if start == end: return [start]
        queue = deque([(start, [start])])
        visited_path = {start}
        while queue:
            current, path = queue.popleft()
            for neighbor in self.adj.get(current, []):
                if neighbor not in visited_path:
                    if neighbor == end: return path + [neighbor]
                    visited_path.add(neighbor)
                    queue.append((neighbor, path + [neighbor]))
        return None

    def _solve_with_backtracking(self, node_to_color, colors, domains):
        assignment = colors.copy()
        unassigned = [n for n, c in assignment.items() if c is None]
        
        if not unassigned and node_to_color in assignment:
             return assignment, assignment.get(node_to_color)

        if node_to_color in unassigned:
            unassigned.remove(node_to_color)
            unassigned.insert(0, node_to_color)
        
        search_domains = {k: v[:] for k, v in domains.items()}
        success = self._backtrack(assignment, unassigned, search_domains)
        return (assignment, assignment.get(node_to_color)) if success else (None, None)

    def _backtrack(self, assignment, unassigned, domains):
        if not unassigned: return True
        var = self._select_unassigned_var_mrv_degree(unassigned, domains)
        for color in self._order_colors_lcv(var, assignment):
            assignment[var] = color
            trail = []
            consistent = True
            for neighbor in self.adj.get(var, []):
                if assignment.get(neighbor) is None and color in domains.get(neighbor, []):
                    domains[neighbor].remove(color)
                    trail.append((neighbor, color))
                    if not domains[neighbor]:
                        consistent = False
                        break
            if consistent:
                if self._backtrack(assignment, [v for v in unassigned if v != var], domains):
                    return True
            for neighbor, removed_color in trail:
                domains[neighbor].append(removed_color)
            assignment[var] = None
        return False

    def _select_unassigned_var_mrv_degree(self, unassigned, domains):
        return min(unassigned, key=lambda var: (len(domains.get(var, [])), -len(self.adj.get(var, []))))

    def _order_colors_lcv(self, var, assignment):
        color_conflicts = {}
        for color in self.domains.get(var, []):
            conflicts = 0
            for neighbor in self.adj.get(var, []):
                if assignment.get(neighbor) is None and color in self.domains.get(neighbor, []):
                    conflicts += 1
            color_conflicts[color] = conflicts
        global_counts = {c: 0 for c in self.available_colors}
        for node_color in self.colors.values():
            if node_color in global_counts: global_counts[node_color] += 1
        return sorted(self.domains.get(var, []), key=lambda c: (color_conflicts.get(c, 0), global_counts.get(c, 0), c))
        
    def _ac3(self, queue=None):
        if queue is None: queue = deque([(u, v) for u in self.adj for v in self.adj[u]])
        else: queue = deque(queue)
        while queue:
            xi, xj = queue.popleft()
            if self._revise(xi, xj):
                if not self.domains[xi]: return False
                for xk in self.adj[xi]:
                    if xk != xj: queue.append((xk, xi))
        return True

    def _revise(self, xi, xj):
        revised = False
        for x_color in self.domains.get(xi, [])[:]:
            if len(self.domains.get(xj, [])) == 1 and x_color in self.domains.get(xj, []):
                self.domains[xi].remove(x_color)
                revised = True
        return revised

    def _get_connected_component(self, start_node, colors):
        if start_node not in colors: return [], []
        component, q, visited_comp = set(), deque([start_node]), {start_node}
        while q:
            node = q.popleft()
            component.add(node)
            for neighbor in self.adj.get(node, []):
                if neighbor not in visited_comp:
                    visited_comp.add(neighbor)
                    q.append(neighbor)
        unassigned = [n for n in component if colors.get(n) is None]
        return list(component), unassigned