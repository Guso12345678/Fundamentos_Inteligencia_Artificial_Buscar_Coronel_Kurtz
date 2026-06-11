import random
import time
import re
import copy
import heapq

class Palace:
    def __init__(self, size=6, num_cliffs=3):
        self.size = size
        self.possible_percepts = [
            "breeze",
            "foul_smell",
            "glow",
            "wall_top",
            "wall_bottom",
            "wall_left",
            "wall_right",
            "scream",
            "CK_with_CW",
        ]
        self.num_cliffs = num_cliffs
        self.shuffle()
        self.percept_indexes = {
            percept: i for i, percept in enumerate(self.possible_percepts)
        }
        self.just_detonated = False

    def reset(self):
        self.CW = self.CW_start.copy()
        self.CK = self.CK_start.copy()
        self.monster = self.monster_start
        self.just_detonated = False

    def random_coords(self):
        return (random.randint(1, self.size), random.randint(1, self.size))

    def shuffle(self):
        self.CW_start = [1, 1]
        self.CW = self.CW_start.copy()
        self.exit = None
        while self.exit is None or self.exit == tuple(self.CW):
            self.exit = self.random_coords()
        self.cliffs = []
        while len(self.cliffs) != self.num_cliffs:
            coord = self.random_coords()
            if coord != tuple(self.CW) and coord != self.exit and coord not in self.cliffs:
                self.cliffs.append(coord)
        self.monster = None
        while self.monster is None or self.monster == tuple(self.CW) or self.monster == self.exit or self.monster in self.cliffs:
            self.monster = self.random_coords()
        self.monster_start = self.monster
        self.CK = None
        while self.CK is None or self.CK == tuple(self.CW) or self.CK == self.monster or self.CK in self.cliffs:
            self.CK = self.random_coords()
        self.CK = list(self.CK)
        self.CK_start = self.CK.copy()
        self.just_detonated = False

    def get_environment(self, position=None):
        if position is None:
            position = self.CW
        else:
            position = (position[0] - 1 + self.CW_start[0], position[1] - 1 + self.CW_start[1])
        breeze = any(is_adjacent(position, p) for p in self.cliffs) or tuple(position) in self.cliffs
        foul_smell = is_adjacent(position, self.monster) or tuple(position) == self.monster
        glow = is_adjacent(position, self.exit)
        wall_top = position[0] == 1
        wall_bottom = position[0] == self.size
        wall_left = position[1] == 1
        wall_right = position[1] == self.size
        scream = self.just_detonated and self.monster == (-100, -100)
        CK_with_CW = tuple(self.CK) == tuple(position)
        self.just_detonated = False
        return (breeze, foul_smell, glow, wall_top, wall_bottom, wall_left, wall_right, scream, CK_with_CW)

    def move(self, direction):
        move_CK = self.CW == self.CK
        CW = self.CW
        CK = self.CK
        managed_to_move = False
        if direction == "up" and not CW[0] == 1:
            CW[0] -= 1
            managed_to_move = True
        elif direction == "down" and not CW[0] == self.size:
            CW[0] += 1
            managed_to_move = True
        elif direction == "left" and not CW[1] == 1:
            CW[1] -= 1
            managed_to_move = True
        elif direction == "right" and not CW[1] == self.size:
            CW[1] += 1
            managed_to_move = True
        if move_CK:
            self.CK = CW
        return managed_to_move, self.check_state()

    def exit_palace(self):
        if self.CW == self.CK and tuple(self.CW) == self.exit:
            return True
        else:
            return False

    def check_state(self):
        position = tuple(self.CW)
        if position in self.cliffs or position == self.monster:
            return False
        return True

    def use_weapon(self):
        self.just_detonated = True
        if is_adjacent(self.CW, self.monster):
            self.monster = (-100, -100)

    def draw(self, states, CW=None, CK=None):
        if CW is None:
            CW = self.CW
        else:
            CW = (CW[0] - 1 + self.CW_start[0], CW[1] - 1 + self.CW_start[1])
        if CK is None:
            CK = self.CK
        else:
            CK = (CK[0] - 1 + self.CW_start[0], CK[1] - 1 + self.CW_start[1])
        drawing = "      " + "     ".join(str(i) for i in range(self.size)) + "\n"
        drawing += "  +" + "--------+" * self.size + "\n"
        traps = {"P", "M", "S"}
        i_start, j_start = self.CW_start
        for i in range(1, self.size + 1):
            row = f"{i-1} "
            for j in range(1, self.size + 1):
                position = (i + 1 - i_start, j + 1 - j_start)
                state = states.get(position, {})
                if len(state) == 0:
                    row += "|  xx   "
                elif len(state) < 3 and not 1 in state.values():
                    doubt = list(traps - set(list(state.keys())))
                    if len(doubt) == 1:
                        row += f"|  {doubt[0]}?  "
                    else:
                        row += f"|{doubt[0]}?{doubt[1]}?"
                else:
                    if [i, j] == list(CK):
                        if self.CK == CW:
                            row += "| CWCK  "
                        else:
                            row += "|       "
                    elif [i, j] == list(CW):
                        row += "|  CW   "
                    elif (i, j) in self.cliffs:
                        row += "|   P   "
                    elif (i, j) == self.monster:
                        row += "|   M   "
                    elif (i, j) == self.exit:
                        row += "|   S   "
                    else:
                        row += "|       "
            row += "|"
            drawing += row + "\n  +" + "--------+" * self.size + "\n"
        print(drawing)

class CaptainWillard:
    def __init__(self, environment, type="user", delay=0, weapon_uses=1):
        self.weapon_uses = weapon_uses
        self.environment = environment
        self.percept_indexes = self.environment.percept_indexes
        self.position = [1, 1]
        self.directions = {
            "w": "up",
            "s": "down",
            "a": "left",
            "d": "right",
            "exit": "x",
        }
        self.type = type
        self.move_list = []
        self.list_index = 0
        self.delay = delay
        self.path_to_follow = []

    def reset(self):
        self.move_list = []
        self.list_index = 0
        self.position = [1, 1]
        self.path_to_follow = []

    def get_position(self):
        return tuple(self.position)

    def use_weapon(self, direction=None):
        if self.weapon_uses > 0:
            self.environment.use_weapon()
            self.weapon_uses -= 1

    def exit_palace(self):
        return self.environment.exit_palace()

    def get_percepts(self, position):
        return self.environment.get_environment(position)

    def move(self, direction):
        managed_to_move, survived = self.environment.move(direction)
        if managed_to_move:
            if direction == "up":
                self.position[0] -= 1
            elif direction == "down":
                self.position[0] += 1
            elif direction == "left":
                self.position[1] -= 1
            elif direction == "right":
                self.position[1] += 1
        return survived

    def act(self, action):
        if action == "use weapon":
            self.use_weapon()
            print("Monster eliminated! You can now move through its cell.")
            return True, True
        elif action == "x" or action == "exit":
            has_escaped = self.exit_palace()
            if has_escaped:
                print("CONGRATULATIONS!!! You managed to escape")
            return not has_escaped, has_escaped
        else:
            return self.move(action), False

    def get_next_move(self):
        input("Press Enter to move...")
        if self.path_to_follow:
            next_move = self.path_to_follow.pop(0)
            return next_move
        else:
            return None

    def display_possible_moves(self, possible_moves):
        if possible_moves:
            print("Possible moves:", ", ".join(list(zip(*possible_moves))[0]))
        else:
            print("No possible moves")

    def get_adjacent_positions(self, position=None):
        if position is None:
            position = self.position
        up = (position[0] - 1, position[1])
        down = (position[0] + 1, position[1])
        left = (position[0], position[1] - 1)
        right = (position[0], position[1] + 1)
        return up, down, left, right

    def set_move_list(self, lista):
        self.move_list = lista
        self.list_index = 0

    def set_type(self, value):
        self.type = value

def is_adjacent(pos1, pos2):
    return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1]) == 1

class CaptainWillardKB(CaptainWillard):
    def __init__(self, environment, delay=0):
        CaptainWillard.__init__(self, environment, delay=delay)
        self.KB = dict()
        self.KB_format = [
            "B",
            "O",
            "R",
            "P",
            "M",
            "S",
            "PU",
            "PD",
            "PL",
            "PR",
            "MU",
            "MD",
            "ML",
            "MR",
            "SU",
            "SD",
            "SL",
            "SR",
        ]
        self.indexes = {self.KB_format[i]: i for i in range(len(self.KB_format))}
        self.base_clauses = set()
        self.set_base_clauses()
        self.room_states = dict()
        self.monster_position = None
        self.exit_position = None
        self.path_to_follow = []

    def reset(self):
        self.base_clauses = set()
        self.room_states = dict()
        self.monster_position = None
        self.exit_position = None
        self.path_to_follow = []
        super().reset()

    def get_KB_copy(self):
        return copy.deepcopy(self.KB)

    def get_room_states_copy(self):
        return copy.deepcopy(self.room_states)

    def handle_percepts(self, percepts, position, KB, room_states):
        self.set_wall_info(position, percepts, KB)
        self.add_knowledge_from_percepts(percepts, KB, position)
        self.ask_everything(position, KB, room_states)
        return KB, room_states

    def perceive_and_act(self):
        self.set_clear(self.get_position(), self.KB, self.room_states)
        ok = True
        victory = False  # Añadido para corregir la lógica de victoria
        while ok:
            position = self.get_position()
            percepts = self.get_percepts(position)
            self.handle_percepts(percepts, position, self.KB, self.room_states)
            self.draw()
            if percepts[self.percept_indexes["foul_smell"]]:
                self.use_weapon()
                print("Monster eliminated! You can now move through its cell.")
            possible_moves = self.get_possible_moves(percepts, position)
            self.display_possible_moves(possible_moves)

            self.path_to_follow = self.find_safe_path(position, tuple(self.environment.CK)) + self.find_safe_path(tuple(self.environment.CK), tuple(self.environment.exit))

            if position == self.environment.exit and tuple(self.position) == tuple(self.environment.CK):
                print("CONGRATULATIONS!!! You managed to escape")
                victory = True
                break

            action = self.get_next_move()
            if action is None:
                break
            ok, victory = self.act(action)
            if not ok:  # Recalcular ruta si descubre un precipicio
                self.path_to_follow = self.find_safe_path(self.get_position(), tuple(self.environment.CK)) + self.find_safe_path(tuple(self.environment.CK), tuple(self.environment.exit))
            if victory:
                break  # Salir del bucle si se alcanza la victoria
        if not victory:
            print("You lost")
        return ok, victory

    def set_base_clauses(self):
        for a, b in [("B", "P"), ("O", "M"), ("R", "S")]:
            self.base_clauses.add(
                self.parse_proposition(f"¬{a} V {b}U V {b}D V {b}L V {b}R")
            )
            for k in ["U", "D", "L", "R"]:
                self.base_clauses.add(self.parse_proposition(f"{a} V ¬{b}{k}"))

    def parse_proposition(self, proposition):
        pattern = r"\s(?![^(]*\))"
        splitted = re.split(pattern, proposition)
        parsed = [-1 for _ in range(len(self.indexes))]
        for p in splitted:
            if p.startswith("-") or p.startswith("¬") or p.startswith("~"):
                parsed[self.indexes[p[1:]]] = 0
            elif p in self.indexes:
                parsed[self.indexes[p]] = 1
        return tuple(parsed)

    def add_to_KB(self, room, knowledge=None, KB=None):
        if KB is None:
            KB = self.KB
        if room not in KB:
            KB[room] = set(self.base_clauses)
        if knowledge is not None:
            if isinstance(knowledge, str):
                knowledge = self.parse_proposition(knowledge)
            KB[room].add(knowledge)

    def remove_from_KB(self, room, knowledge, KB=None):
        if KB is None:
            KB = self.KB
        if room in KB:
            if isinstance(knowledge, str):
                knowledge = self.parse_proposition(knowledge)
            KB[room] -= {knowledge}

    def not_clause(self, clause):
        if clause.startswith("-") or clause.startswith("¬") or clause.startswith("~"):
            clause = clause[1:]
        else:
            clause = "¬" + clause
        return clause

    def convert_to_clause(self, c):
        clause = ""
        for i, v in enumerate(c):
            if v == 0:
                clause += "¬" + self.KB_format[i] + " V "
            elif v == 1:
                clause += self.KB_format[i] + " V "
        return clause[:-3]

    def ask(self, room, alpha, KB=None):
        if KB is None:
            KB = self.KB
        if room not in KB:
            self.add_to_KB(room, KB)
        clauses = set(KB[room])
        clauses.add(self.parse_proposition(self.not_clause(alpha)))
        new = set()
        while True:
            clause_list = list(clauses)
            for i, ci in enumerate(clause_list):
                for cj in clause_list[i + 1 :]:
                    resolvents = self.PL_resolve(ci, cj)
                    if -len(self.indexes) in [sum(r) for r in resolvents]:
                        return True
                    new = new | resolvents
            if new <= clauses:
                return False
            clauses = clauses | new

    def PL_resolve(self, qi, qj):
        resolvents = set()
        for i, q in enumerate(qi):
            if q != -1 and qj[i] != -1 and q == (not qj[i]):
                resolvent = [
                    self.get_bit_value_pl_resolve(qi, qj, k, i) for k in range(len(qi))
                ]
                if None not in resolvent:
                    resolvents.add(tuple(resolvent))
        return resolvents

    def get_bit_value_pl_resolve(self, qi, qj, k, i):
        if k == i:
            return -1
        elif qi[k] == -1:
            return qj[k]
        elif qj[k] == -1:
            return qi[k]
        elif qj[k] != qi[k]:
            return None
        else:
            return qi[k] or qj[k]

    def percepts_to_knowledge(self, percepts):
        return [
            tuple([-1 if k != i else percepts[i] for k in range(len(self.KB_format))])
            for i in range(3)
        ]

    def add_knowledge_from_percepts(self, percepts, KB, position=None):
        scream = percepts[self.percept_indexes["scream"]]
        if scream:
            self.remove_from_KB(position, "O", KB)
            if self.monster_position is not None:
                self.remove_from_KB(self.monster_position, "M", KB)
                self.room_states[self.monster_position]["M"] = 0
        for knowledge in self.percepts_to_knowledge(percepts):
            self.add_to_KB(position, knowledge, KB)

    def set_clear(self, cell, KB, room_states, also_S=True):
        if also_S:
            max_index = 6
        else:
            max_index = 5
        for i in self.KB_format[3:max_index]:
            self.add_to_KB(cell, "¬" + i, KB)
            if cell not in room_states:
                room_states[cell] = dict()
            room_states[cell][i] = 0

    def ask_everything(self, cell, KB, room_states):
        self.update_KB(cell, KB, room_states)
        adjacent = self.get_adjacent_positions(cell)
        for i, q in enumerate(self.KB_format[6:]):
            cell_adjacent = adjacent[(i) % 4]
            if q[0] not in room_states.get(cell_adjacent, {}):
                KB_entails_q = self.ask(cell, q, KB)
                if KB_entails_q:
                    self.set_adjacent_cells_property(
                        cell_adjacent, q[0], 1, KB, room_states
                    )
                else:
                    KB_entails_not_q = self.ask(cell, "¬" + q, KB)
                    if KB_entails_not_q:
                        self.set_adjacent_cells_property(
                            cell_adjacent, q[0], 0, KB, room_states
                        )

    def set_adjacent_cells_property(self, adjacent_position, property, value, KB, room_states):
        proposition = property if value else "¬" + property
        self.add_to_KB(adjacent_position, proposition, KB)
        if adjacent_position not in room_states:
            room_states[adjacent_position] = dict()
        room_states[adjacent_position][property] = value
        if property == "M" and value == 1:
            self.monster_position = adjacent_position
        elif property == "S" and value == 1:
            self.exit_position = adjacent_position

    def update_KB(self, cell, KB, room_states):
        positions = {0: "U", 1: "D", 2: "L", 3: "R"}
        self.set_clear(cell, KB, room_states, also_S=False)
        for p, adjacent in enumerate(self.get_adjacent_positions(cell)):
            state = room_states.get(adjacent, {})
            for s, v in state.items():
                proposition = s + positions[p]
                if v == 0:
                    proposition = "¬" + proposition
                self.add_to_KB(cell, proposition, KB)

    def set_wall_info(self, position, percepts, KB):
        positions = {3: "U", 4: "D", 5: "L", 6: "R"}
        for i, adjacent_position in enumerate(self.get_adjacent_positions(position), 3):
            if percepts[i]:
                for j in range(len(self.KB_format)):
                    clause = [-1 for _ in range(len(self.KB_format))]
                    clause[j] = 0
                    self.add_to_KB(adjacent_position, tuple(clause), KB)
                for k in ["P", "M", "S"]:
                    proposition = "¬" + k + positions[i]
                    self.add_to_KB(position, proposition, KB)

    def get_possible_moves(self, percepts, position=None, KB=None, room_states=None, CK_with_CW=False):
        if position is None:
            position = self.get_position()
        if room_states is None:
            room_states = self.room_states
        if KB is None:
            KB = self.KB
        actions = []
        positions = {3: "up", 4: "down", 5: "left", 6: "right"}
        if (percepts[self.percept_indexes["CK_with_CW"]] or CK_with_CW) and room_states[position].get("S", 0):
            actions.append(("exit", (None, None)))
        for i, adjacent_position in enumerate(self.get_adjacent_positions(position), 3):
            if not percepts[i] and self.is_safe(adjacent_position, room_states):
                actions.append((positions[i], adjacent_position))
        return actions

    def is_safe(self, position, room_states):
        if position is None:
            position = self.get_position()
        if room_states is None:
            room_states = self.room_states
        room_state = room_states.get(position, None)
        return (
            room_state is not None
            and not room_state.get("M", 1)
            and not room_state.get("P", 1)
        )

    def find_safe_path(self, start, goal):
        # Usar A* para encontrar la ruta más segura
        def heuristic(a, b):
            return abs(a[0] - b[0]) + abs(a[1] - b[1])

        frontier = []
        heapq.heappush(frontier, (0, start))
        came_from = {}
        cost_so_far = {}
        came_from[start] = None
        cost_so_far[start] = 0

        while not len(frontier) == 0:
            current = heapq.heappop(frontier)[1]

            if current == goal:
                break

            for next in self.get_adjacent_positions(current):
                if 1 <= next[0] <= self.environment.size and 1 <= next[1] <= self.environment.size:
                    new_cost = cost_so_far[current] + 1
                    if tuple(next) not in cost_so_far or new_cost < cost_so_far[tuple(next)]:
                        cost_so_far[tuple(next)] = new_cost
                        priority = new_cost + heuristic(goal, next)
                        heapq.heappush(frontier, (priority, next))
                        came_from[tuple(next)] = tuple(current)

        path = []
        current = tuple(goal)
        while current != tuple(start):
            prev = came_from[current]
            if prev[0] < current[0]:
                path.append("down")
            elif prev[0] > current[0]:
                path.append("up")
            elif prev[1] < current[1]:
                path.append("right")
            elif prev[1] > current[1]:
                path.append("left")
            current = prev
        path.reverse()
        return path
    def draw(self):
        self.environment.draw(self.room_states)

def main_2(): 
    palace = Palace()
    agent = CaptainWillardKB(palace)
    agent.perceive_and_act()

if __name__ == "__main__": 
    main_2()
