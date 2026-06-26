
from queue import PriorityQueue


class search_state:
    def __init__(self, position):
        self.position = position  # (row, col)

    def get_heuristic(self, goal):
        # Chebyshev distance for 8-direction moves
        x1, y1 = self.position
        x2, y2 = goal.position
        return max(abs(x1 - x2), abs(y1 - y2))

    def __eq__(self, other):
        return isinstance(other, search_state) and self.position == other.position

    def __hash__(self):
        return hash(self.position)


class search_node:
    def __init__(self, state, parent=None, action=None, path_cost=0, depth=0):
        self.state = state
        self.parent = parent
        self.action = action
        self.path_cost = path_cost
        self.depth = depth

    def get_f_score(self, goal):
        return self.path_cost + self.state.get_heuristic(goal)

    def __lt__(self, other):
        return self.path_cost < other.path_cost


class nodes_to_explore:
    def __init__(self):
        self.elements = PriorityQueue()

    def empty(self):
        return self.elements.empty()

    def put(self, node, goal):
        priority = node.get_f_score(goal)
        self.elements.put((priority, node))

    def get(self):
        return self.elements.get()[1]

    def contains_state(self, state):
        return any(node.state == state for _, node in self.elements.queue)


class maze_problem:
    def __init__(self, maze, start_pos, goal_pos):
        self.maze = maze
        self.start_state = search_state(start_pos)
        self.goal_state = search_state(goal_pos)
        self.rows = len(maze)
        self.cols = len(maze[0])

    def get_start_state(self):
        return self.start_state

    def is_goal(self, state):
        return state == self.goal_state

    def get_successors(self, state):
        # 8-direction moves
        directions = {
            'up': (-1, 0),
            'down': (1, 0),
            'left': (0, -1),
            'right': (0, 1),
            'up-left': (-1, -1),
            'up-right': (-1, 1),
            'down-left': (1, -1),
            'down-right': (1, 1)
        }

        successors = []
        x, y = state.position
        for action, (dx, dy) in directions.items():
            nx, ny = x + dx, y + dy
            if 0 <= nx < self.rows and 0 <= ny < self.cols:
                if self.maze[nx][ny] == 0:  # free cell
                    next_state = search_state((nx, ny))
                    cost = 1.414 if dx != 0 and dy != 0 else 1  # diagonal cost ≈ √2
                    successors.append((action, next_state, cost))
        return successors


class maze_solver:
    def __init__(self, problem):
        self.problem = problem
        self.nodes_to_explore = nodes_to_explore()
        self.explored = set()

    def reconstruct_path(self, node):
        path = []
        while node.parent is not None:
            path.append(node.action)
            node = node.parent
        path.reverse()
        return path

    def search(self):
        start_node = search_node(state=self.problem.get_start_state())
        self.nodes_to_explore.put(start_node, self.problem.goal_state)

        while not self.nodes_to_explore.empty():
            current_node = self.nodes_to_explore.get()
            current_state = current_node.state

            if self.problem.is_goal(current_state):
                return self.reconstruct_path(current_node)

            self.explored.add(current_state)

            for action, next_state, cost in self.problem.get_successors(current_state):
                if next_state in self.explored or self.nodes_to_explore.contains_state(next_state):
                    continue
                next_node = search_node(
                    state=next_state,
                    parent=current_node,
                    action=action,
                    path_cost=current_node.path_cost + cost,
                    depth=current_node.depth + 1
                )
                self.nodes_to_explore.put(next_node, self.problem.goal_state)

        return None


class path_planner:
    def __init__(self, maze, location, goal):
        self.maze = maze
        self.location = location
        self.goal = goal

    def get_path(self):
        problem = maze_problem(self.maze, self.location, self.goal)
        solver = maze_solver(problem)
        path = solver.search()

        if path is not None:
            print("Path found:", path)
        else:
            print("No path found")

maze = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,1,1,0,0,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,0,0,1,1,1,1,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,0,0,0,0,0,0,1,1,1,1,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1],
    [1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,1,1,1,1,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,1],
    [1,1,1,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,0,0,1],
    [1,1,1,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,0,0,1],
    [1,1,1,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,1,1,1],
    [1,1,1,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,0,0,1],
    [1,1,1,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,1,1,1],
    [1,1,1,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,0,0,1],
    [1,1,1,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,0,0,1],
    [1,1,1,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,0,0,1],
    [1,1,1,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,0,0,1],
    [1,1,0,0,0,0,0,0,0,0,0,1,1,1,1,1,1,0,0,0,0,0,0,0,1],
    [1,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,0,0,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,0,0,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,1,1,0,0,0,1,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1]
]

location = (5, 5)  
goal = (20, 8)

planner = path_planner(maze, location, goal)
planner.get_path()

