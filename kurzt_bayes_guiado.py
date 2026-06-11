import random
import copy
import sys

def generate_board():
    board = [[[] for _ in range(6)] for _ in range(6)]
    board[0][0].append("CW")

    elements = {'F': 1, 'P': 1, 'D': 1, 'M': 1, 'CK': 1, 'S': 1}
    for elem, quantity in elements.items():
        while quantity > 0:
            room = board[random.randint(0, 5)][random.randint(0, 5)]
            if "CW" not in room and not room:
                room.append(elem)
                quantity -= 1

    return board

def get_perceptions(signal, board, row, col):
    data = {'fire': 0, 'spikes': 0, 'darts': 0, 'monster': 0, 'glow': 0, 'wall_up': 0, 'wall_down': 0, 'wall_left': 0, 'wall_right': 0, 'scream': 0}

    if row == 0:
        data['wall_up'] = 1
    if row == 5:
        data['wall_down'] = 1
    if col == 0:
        data['wall_left'] = 1
    if col == 5:
        data['wall_right'] = 1

    adjacent = {
        'up': (row-1, col),
        'down': (row+1, col),
        'left': (row, col-1),
        'right': (row, col+1)
    }

    for direction, (i, j) in adjacent.items():
        if 0 <= i < 6 and 0 <= j < 6:
            if 'P' in board[i][j]:
                data['spikes'] = 1
            if 'F' in board[i][j]:
                data['fire'] = 1
            if 'D' in board[i][j]:
                data['darts'] = 1
            if 'M' in board[i][j]:
                data['monster'] = 1
            if 'S' in board[i][j]:
                data['glow'] = 1

    if signal:
        data['scream'] = 1

    return data

def print_boards(board, x, y, monster_dict, exit_dict, fire_traps_dict, spikes_traps_dict, darts_traps_dict, found, monster_eliminated):
    monster_board = [['      ' for _ in range(6)] for _ in range(6)]
    exit_board = [['      ' for _ in range(6)] for _ in range(6)]
    traps_board = [['      ' for _ in range(6)] for _ in range(6)]

    fire_traps_board = [['      ' for _ in range(6)] for _ in range(6)]
    spikes_traps_board = [['      ' for _ in range(6)] for _ in range(6)]
    darts_traps_board = [['      ' for _ in range(6)] for _ in range(6)]

    safe_monster_count = 0
    safe_exit_count = 0
    safe_fire_traps_count = 0
    safe_spikes_traps_count = 0
    safe_darts_traps_count = 0
    fire_traps_count = 0
    spikes_traps_count = 0
    darts_traps_count = 0
    monsters_count = 0
    exits_count = 0

    for value in monster_dict.values():
        if value == "SAFE" or value == "SAFE COLOR":
            safe_monster_count += 1
        elif value == "M?":
            monsters_count += 1
    for value in exit_dict.values():
        if value == "SAFE" or value == "SAFE COLOR":
            safe_exit_count += 1
        elif value == "S?":
            exits_count += 1
    for value in fire_traps_dict.values():
        if value == "SAFE" or value == "SAFE COLOR":
            safe_fire_traps_count += 1
        elif value == "T?":
            fire_traps_count += 1
    for value in spikes_traps_dict.values():
        if value == "SAFE" or value == "SAFE COLOR":
            safe_spikes_traps_count += 1
        elif value == "T?":
            spikes_traps_count += 1
    for value in darts_traps_dict.values():
        if value == "SAFE" or value == "SAFE COLOR":
            safe_darts_traps_count += 1
        elif value == "T?":
            darts_traps_count += 1

    if not monster_eliminated:
        for key, value in monster_dict.items():
            if value == "SAFE":
                monster_board[key[0]][key[1]] = '  0   '
            elif value == "M?":
                monster_board[key[0]][key[1]] = '  M?  '
            elif value == "SAFE COLOR":
                monster_board[key[0]][key[1]] = '  0   '
            else:
                if monsters_count == 0:
                    value = 1 / (36 - safe_monster_count - monsters_count)
                    monster_board[key[0]][key[1]] = f"{value:.4f}"
                else:
                    monster_dict[(key[0], key[1])] = "SAFE"
                    monster_board[key[0]][key[1]] = '  0   '

    if monster_eliminated:
        for key, value in monster_dict.items():
            monster_board[key[0]][key[1]] = '  0   '

    for key, value in exit_dict.items():
        if value == "SAFE":
            exit_board[key[0]][key[1]] = '  0   '
        elif value == "S?":
            exit_board[key[0]][key[1]] = '  S?  '
        elif value == "SAFE COLOR":
            exit_board[key[0]][key[1]] = '  0   '
        else:
            if exits_count == 0:
                value = 1 / (36 - safe_exit_count - exits_count)
                exit_board[key[0]][key[1]] = f"{value:.4f}"
            else:
                exit_dict[(key[0], key[1])] = "SAFE"
                exit_board[key[0]][key[1]] = '  0   '

    for key, value in fire_traps_dict.items():
        if value == "SAFE":
            fire_traps_board[key[0]][key[1]] = '  0   '
        elif value == "T?":
            fire_traps_board[key[0]][key[1]] = '  T?  '
        elif value == "SAFE COLOR":
            fire_traps_board[key[0]][key[1]] = '  0   '
        else:
            if fire_traps_count == 0:
                fire_traps_board[key[0]][key[1]] = f"{1 / (36 - safe_fire_traps_count - fire_traps_count):.4f}"
            else:
                fire_traps_dict[(key[0], key[1])] = "SAFE"
                fire_traps_board[key[0]][key[1]] = '  0   '

    for key, value in spikes_traps_dict.items():
        if value == "SAFE":
            spikes_traps_board[key[0]][key[1]] = '  0   '
        elif value == "T?":
            spikes_traps_board[key[0]][key[1]] = '  T?  '
        elif value == "SAFE COLOR":
            spikes_traps_board[key[0]][key[1]] = '  0   '
        else:
            if spikes_traps_count == 0:
                spikes_traps_board[key[0]][key[1]] = f"{1 / (36 - safe_spikes_traps_count - spikes_traps_count):.4f}"
            else:
                spikes_traps_dict[(key[0], key[1])] = "SAFE"
                spikes_traps_board[key[0]][key[1]] = '  0   '

    for key, value in darts_traps_dict.items():
        if value == "SAFE":
            darts_traps_board[key[0]][key[1]] = '  0   '
        elif value == "T?":
            darts_traps_board[key[0]][key[1]] = '  T?  '
        elif value == "SAFE COLOR":
            darts_traps_board[key[0]][key[1]] = '  0   '
        else:
            if darts_traps_count == 0:
                darts_traps_board[key[0]][key[1]] = f"{1 / (36 - safe_darts_traps_count - darts_traps_count):.4f}"
            else:
                darts_traps_dict[(key[0], key[1])] = "SAFE"
                darts_traps_board[key[0]][key[1]] = '  0   '

    old_x, old_y = find_cw_coordinates(board)
    if "CW" in board[old_x][old_y]:
        board[old_x][old_y].remove("CW")
    board[x][y].append("CW")

    new_x, new_y = find_cw_coordinates(board)
    if not found:
        fire_traps_board[new_x][new_y] = '  CW  '
        spikes_traps_board[new_x][new_y] = '  CW  '
        darts_traps_board[new_x][new_y] = '  CW  '
        monster_board[new_x][new_y] = '  CW  '
        exit_board[new_x][new_y] = '  CW  '
    else:
        fire_traps_board[new_x][new_y] = 'CW--CK'
        spikes_traps_board[new_x][new_y] = 'CW--CK'
        darts_traps_board[new_x][new_y] = 'CW--CK'
        monster_board[new_x][new_y] = 'CW--CK'
        exit_board[new_x][new_y] = 'CW--CK'

    def process_list(warning, lst):
        numeric_sum = 0
        warning_count = 0
        new_list = []
        for sublist in lst:
            for value in sublist:
                if value == warning:
                    warning_count += 1
                elif value == '  CW  ' or value == 'CW--CK':
                    pass
                else:
                    numeric_sum += float(value)
        if warning_count > 0:
            exchange_value = 1 / warning_count
        for sublist in lst:
            modified_list = [f"{exchange_value:.4f}" if value == warning else value for value in sublist]
            new_list.append(modified_list)

        return new_list

    new_monster_board = process_list("  M?  ", monster_board)
    new_exit_board = process_list("  S?  ", exit_board)
    new_fire_traps_board = process_list("  T?  ", fire_traps_board)
    new_spikes_traps_board = process_list("  T?  ", spikes_traps_board)
    new_darts_traps_board = process_list("  T?  ", darts_traps_board)

    for i in range(6):
        for j in range(6):
            if new_darts_traps_board[i][j] == '  CW  ' or new_darts_traps_board[i][j] == 'CW--CK':
                traps_board[i][j] = new_darts_traps_board[i][j]
            else:
                value = float(new_fire_traps_board[i][j]) + float(new_spikes_traps_board[i][j]) + float(new_darts_traps_board[i][j])
                if value == 0.0:
                    traps_board[i][j] = '  0   '
                elif value >= 1.0:
                    traps_board[i][j] = '  1   '
                else:
                    traps_board[i][j] = f"{value:.4f}"

    for key, value in monster_dict.items():
        if value == "SAFE COLOR":
            new_monster_board[key[0]][key[1]] = '  0   '
    for key, value in exit_dict.items():
        if value == "SAFE COLOR":
            new_exit_board[key[0]][key[1]] = '  0   '
    for key, value in fire_traps_dict.items():
        if value == "SAFE COLOR":
            traps_board[key[0]][key[1]] = '  0   '
    if not found:
        traps_board[new_x][new_y] = '  CW  '
        new_monster_board[new_x][new_y] = '  CW  '
        new_exit_board[new_x][new_y] = '  CW  '
    else:
        traps_board[new_x][new_y] = 'CW--CK'
        new_monster_board[new_x][new_y] = 'CW--CK'
        new_exit_board[new_x][new_y] = 'CW--CK'

    for i in range(6):
        for j in range(6):
            if traps_board[i][j] == '  1   ':
                if fire_traps_board[i][j] == '  T?  ':
                    traps_board[i][j] = '\033[91m  F   \033[0m'
                elif spikes_traps_board[i][j] == '  T?  ':
                    traps_board[i][j] = '\033[91m  P   \033[0m'
                elif darts_traps_board[i][j] == '  T?  ':
                    traps_board[i][j] = '\033[91m  D   \033[0m'
            if new_exit_board[i][j] == '  1   ' or new_exit_board[i][j] == '  S?  ':
                new_exit_board[i][j] = '\033[92m  S   \033[0m'
            if new_monster_board[i][j] == '  1   ' or new_monster_board[i][j] == '  M?  ':
                new_monster_board[i][j] = '\033[91m  M   \033[0m'

    print_board(new_exit_board, 'EXIT MAP')
    print_board(traps_board, 'TRAPS MAP')
    print_board(new_monster_board, 'MONSTER MAP')

    return board

def print_board(board, title):
    print(title)
    print('    ' + ' '.join(f'  {i}  ' for i in range(6)))
    print('  +' + '--------+' * 6)
    for idx, row in enumerate(board):
        print(f'{idx} | ' + ' | '.join(row) + ' |')
        print('  +' + '--------+' * 6)

def find_cw_coordinates(board):
    for row in range(6):
        for col in range(6):
            if 'CW' in board[row][col] or 'CW--CK' in board[row][col]:
                return row, col

def find_ck_coordinates(board):
    for row in range(6):
        for col in range(6):
            if 'CK' in board[row][col]:
                return row, col

def find_s_coordinates(board):
    for row in range(6):
        for col in range(6):
            if 'S' in board[row][col]:
                return row, col

def KB(board, x, y, perceptions, monster_dict, exit_dict, fire_traps_dict, spikes_traps_dict, darts_traps_dict):
    old_x, old_y = find_cw_coordinates(board)
    if "CW" in board[old_x][old_y]:
        board[old_x][old_y].remove("CW")
    board[x][y].append("CW")

    new_x, new_y = find_cw_coordinates(board)

    monster_dict[(new_x, new_y)] = "SAFE COLOR"
    fire_traps_dict[(new_x, new_y)] = "SAFE COLOR"
    spikes_traps_dict[(new_x, new_y)] = "SAFE COLOR"
    darts_traps_dict[(new_x, new_y)] = "SAFE COLOR"
    if exit_dict.get((new_x, new_y)) != "S?":
        exit_dict[(new_x, new_y)] = "SAFE COLOR"

    if perceptions['fire'] == 1:
        if perceptions['wall_up'] == 0 and fire_traps_dict.get((new_x - 1, new_y)) != "SAFE" and fire_traps_dict.get((new_x - 1, new_y)) != "SAFE COLOR":
            fire_traps_dict[(new_x - 1, new_y)] = "T?"
        if perceptions['wall_down'] == 0 and fire_traps_dict.get((new_x + 1, new_y)) != "SAFE" and fire_traps_dict.get((new_x + 1, new_y)) != "SAFE COLOR":
            fire_traps_dict[(new_x + 1, new_y)] = "T?"
        if perceptions['wall_left'] == 0 and fire_traps_dict.get((new_x, new_y - 1)) != "SAFE" and fire_traps_dict.get((new_x, new_y - 1)) != "SAFE COLOR":
            fire_traps_dict[(new_x, new_y - 1)] = "T?"
        if perceptions['wall_right'] == 0 and fire_traps_dict.get((new_x, new_y + 1)) != "SAFE" and fire_traps_dict.get((new_x, new_y + 1)) != "SAFE COLOR":
            fire_traps_dict[(new_x, new_y + 1)] = "T?"

    if perceptions['spikes'] == 1:
        if perceptions['wall_up'] == 0 and spikes_traps_dict.get((new_x - 1, new_y)) != "SAFE" and spikes_traps_dict.get((new_x - 1, new_y)) != "SAFE COLOR":
            spikes_traps_dict[(new_x - 1, new_y)] = "T?"
        if perceptions['wall_down'] == 0 and spikes_traps_dict.get((new_x + 1, new_y)) != "SAFE" and spikes_traps_dict.get((new_x + 1, new_y)) != "SAFE COLOR":
            spikes_traps_dict[(new_x + 1, new_y)] = "T?"
        if perceptions['wall_left'] == 0 and spikes_traps_dict.get((new_x, new_y - 1)) != "SAFE" and spikes_traps_dict.get((new_x, new_y - 1)) != "SAFE COLOR":
            spikes_traps_dict[(new_x, new_y - 1)] = "T?"
        if perceptions['wall_right'] == 0 and spikes_traps_dict.get((new_x, new_y + 1)) != "SAFE" and spikes_traps_dict.get((new_x, new_y + 1)) != "SAFE COLOR":
            spikes_traps_dict[(new_x, new_y + 1)] = "T?"

    if perceptions['darts'] == 1:
        if perceptions['wall_up'] == 0 and darts_traps_dict.get((new_x - 1, new_y)) != "SAFE" and darts_traps_dict.get((new_x - 1, new_y)) != "SAFE COLOR":
            darts_traps_dict[(new_x - 1, new_y)] = "T?"
        if perceptions['wall_down'] == 0 and darts_traps_dict.get((new_x + 1, new_y)) != "SAFE" and darts_traps_dict.get((new_x + 1, new_y)) != "SAFE COLOR":
            darts_traps_dict[(new_x + 1, new_y)] = "T?"
        if perceptions['wall_left'] == 0 and darts_traps_dict.get((new_x, new_y - 1)) != "SAFE" and darts_traps_dict.get((new_x, new_y - 1)) != "SAFE COLOR":
            darts_traps_dict[(new_x, new_y - 1)] = "T?"
        if perceptions['wall_right'] == 0 and darts_traps_dict.get((new_x, new_y + 1)) != "SAFE" and darts_traps_dict.get((new_x, new_y + 1)) != "SAFE COLOR":
            darts_traps_dict[(new_x, new_y + 1)] = "T?"

    if perceptions['monster'] == 1:
        if perceptions['wall_up'] == 0 and monster_dict.get((new_x - 1, new_y)) != "SAFE" and monster_dict.get((new_x - 1, new_y)) != "SAFE COLOR":
            monster_dict[(new_x - 1, new_y)] = "M?"
        if perceptions['wall_down'] == 0 and monster_dict.get((new_x + 1, new_y)) != "SAFE" and monster_dict.get((new_x + 1, new_y)) != "SAFE COLOR":
            monster_dict[(new_x + 1, new_y)] = "M?"
        if perceptions['wall_left'] == 0 and monster_dict.get((new_x, new_y - 1)) != "SAFE" and monster_dict.get((new_x, new_y - 1)) != "SAFE COLOR":
            monster_dict[(new_x, new_y - 1)] = "M?"
        if perceptions['wall_right'] == 0 and monster_dict.get((new_x, new_y + 1)) != "SAFE" and monster_dict.get((new_x, new_y + 1)) != "SAFE COLOR":
            monster_dict[(new_x, new_y + 1)] = "M?"

    if perceptions['glow'] == 1:
        if perceptions['wall_up'] == 0 and exit_dict.get((new_x - 1, new_y)) != "SAFE" and exit_dict.get((new_x - 1, new_y)) != "SAFE COLOR":
            exit_dict[(new_x - 1, new_y)] = "S?"
        if perceptions['wall_down'] == 0 and exit_dict.get((new_x + 1, new_y)) != "SAFE" and exit_dict.get((new_x + 1, new_y)) != "SAFE COLOR":
            exit_dict[(new_x + 1, new_y)] = "S?"
        if perceptions['wall_left'] == 0 and exit_dict.get((new_x, new_y - 1)) != "SAFE" and exit_dict.get((new_x, new_y - 1)) != "SAFE COLOR":
            exit_dict[(new_x, new_y - 1)] = "S?"
        if perceptions['wall_right'] == 0 and exit_dict.get((new_x, new_y + 1)) != "SAFE" and exit_dict.get((new_x, new_y + 1)) != "SAFE COLOR":
            exit_dict[(new_x, new_y + 1)] = "S?"

    if perceptions['monster'] == 0:
        if perceptions['wall_up'] == 0 and (monster_dict.get((new_x - 1, new_y)) != "SAFE COLOR" or monster_dict.get((new_x - 1, new_y)) is None):
            monster_dict[(new_x - 1, new_y)] = "SAFE"
        if perceptions['wall_down'] == 0 and (monster_dict.get((new_x + 1, new_y)) != "SAFE COLOR" or monster_dict.get((new_x + 1, new_y)) is None):
            monster_dict[(new_x + 1, new_y)] = "SAFE"
        if perceptions['wall_left'] == 0 and (monster_dict.get((new_x, new_y - 1)) != "SAFE COLOR" or monster_dict.get((new_x, new_y - 1)) is None):
            monster_dict[(new_x, new_y - 1)] = "SAFE"
        if perceptions['wall_right'] == 0 and (monster_dict.get((new_x, new_y + 1)) != "SAFE COLOR" or monster_dict.get((new_x, new_y + 1)) is None):
            monster_dict[(new_x, new_y + 1)] = "SAFE"

    if perceptions['fire'] == 0:
        if perceptions['wall_up'] == 0 and (fire_traps_dict.get((new_x - 1, new_y)) != "SAFE COLOR" or fire_traps_dict.get((new_x - 1, new_y)) is None):
            fire_traps_dict[(new_x - 1, new_y)] = "SAFE"
        if perceptions['wall_down'] == 0 and (fire_traps_dict.get((new_x + 1, new_y)) != "SAFE COLOR" or fire_traps_dict.get((new_x + 1, new_y)) is None):
            fire_traps_dict[(new_x + 1, new_y)] = "SAFE"
        if perceptions['wall_left'] == 0 and (fire_traps_dict.get((new_x, new_y - 1)) != "SAFE COLOR" or fire_traps_dict.get((new_x, new_y - 1)) is None):
            fire_traps_dict[(new_x, new_y - 1)] = "SAFE"
        if perceptions['wall_right'] == 0 and (fire_traps_dict.get((new_x, new_y + 1)) != "SAFE COLOR" or fire_traps_dict.get((new_x, new_y + 1)) is None):
            fire_traps_dict[(new_x, new_y + 1)] = "SAFE"

    if perceptions['spikes'] == 0:
        if perceptions['wall_up'] == 0 and (spikes_traps_dict.get((new_x - 1, new_y)) != "SAFE COLOR" or spikes_traps_dict.get((new_x - 1, new_y)) is None):
            spikes_traps_dict[(new_x - 1, new_y)] = "SAFE"
        if perceptions['wall_down'] == 0 and (spikes_traps_dict.get((new_x + 1, new_y)) != "SAFE COLOR" or spikes_traps_dict.get((new_x + 1, new_y)) is None):
            spikes_traps_dict[(new_x + 1, new_y)] = "SAFE"
        if perceptions['wall_left'] == 0 and (spikes_traps_dict.get((new_x, new_y - 1)) != "SAFE COLOR" or spikes_traps_dict.get((new_x, new_y - 1)) is None):
            spikes_traps_dict[(new_x, new_y - 1)] = "SAFE"
        if perceptions['wall_right'] == 0 and (spikes_traps_dict.get((new_x, new_y + 1)) != "SAFE COLOR" or spikes_traps_dict.get((new_x, new_y + 1)) is None):
            spikes_traps_dict[(new_x, new_y + 1)] = "SAFE"

    if perceptions['darts'] == 0:
        if perceptions['wall_up'] == 0 and (darts_traps_dict.get((new_x - 1, new_y)) != "SAFE COLOR" or darts_traps_dict.get((new_x - 1, new_y)) is None):
            darts_traps_dict[(new_x - 1, new_y)] = "SAFE"
        if perceptions['wall_down'] == 0 and (darts_traps_dict.get((new_x + 1, new_y)) != "SAFE COLOR" or darts_traps_dict.get((new_x + 1, new_y)) is None):
            darts_traps_dict[(new_x + 1, new_y)] = "SAFE"
        if perceptions['wall_left'] == 0 and (darts_traps_dict.get((new_x, new_y - 1)) != "SAFE COLOR" or darts_traps_dict.get((new_x, new_y - 1)) is None):
            darts_traps_dict[(new_x, new_y - 1)] = "SAFE"
        if perceptions['wall_right'] == 0 and (darts_traps_dict.get((new_x, new_y + 1)) != "SAFE COLOR" or darts_traps_dict.get((new_x, new_y + 1)) is None):
            darts_traps_dict[(new_x, new_y + 1)] = "SAFE"

    if perceptions['glow'] == 0:
        if perceptions['wall_up'] == 0 and (exit_dict.get((new_x - 1, new_y)) != "SAFE COLOR" or exit_dict.get((new_x - 1, new_y)) is None):
            exit_dict[(new_x - 1, new_y)] = "SAFE"
        if perceptions['wall_down'] == 0 and (exit_dict.get((new_x + 1, new_y)) != "SAFE COLOR" or exit_dict.get((new_x + 1, new_y)) is None):
            exit_dict[(new_x + 1, new_y)] = "SAFE"
        if perceptions['wall_left'] == 0 and (exit_dict.get((new_x, new_y - 1)) != "SAFE COLOR" or exit_dict.get((new_x, new_y - 1)) is None):
            exit_dict[(new_x, new_y - 1)] = "SAFE"
        if perceptions['wall_right'] == 0 and (exit_dict.get((new_x, new_y + 1)) != "SAFE COLOR" or exit_dict.get((new_x, new_y + 1)) is None):
            exit_dict[(new_x, new_y + 1)] = "SAFE"

    return monster_dict, exit_dict, fire_traps_dict, spikes_traps_dict, darts_traps_dict

def print_generated_board(board):
    new_board = [['       ' for _ in range(6)] for _ in range(6)]

    for i in range(len(board)):
        for j in range(len(board[i])):
            if "CK" in board[i][j]:
                new_board[i][j] = '  CK   '
            if "CW" in board[i][j]:
                new_board[i][j] = '  CW   '
            elif "P" in board[i][j]:
                new_board[i][j] = '   P   '
            elif "F" in board[i][j]:
                new_board[i][j] = '   F   '
            elif "D" in board[i][j]:
                new_board[i][j] = '   D   '
            elif "M" in board[i][j]:
                new_board[i][j] = '   M   '
            elif "S" in board[i][j]:
                new_board[i][j] = '   S   '

    print_board(new_board, 'INITIAL BOARD')

def get_user_move():
    move = input("Enter your move (up, down, left, right) or shoot: ").strip().lower()
    while move not in ['up', 'down', 'left', 'right', 'shoot']:
        print("Invalid move. Please enter 'up', 'down', 'left', 'right', or 'shoot'.")
        move = input("Enter your move (up, down, left, right) or shoot: ").strip().lower()
    return move

def main_3():
    board = generate_board()
    initial_board = copy.deepcopy(board)
    cw_pos = find_cw_coordinates(board)
    ck_pos = find_ck_coordinates(board)
    monster_eliminated = False
    coronel_encontrado = False
    received_perceptions = {}
    has_shot = False

    monster_dict = {}
    exit_dict = {}
    fire_traps_dict = {}
    spikes_traps_dict = {}
    darts_traps_dict = {}
    dictionaries = [monster_dict, exit_dict, fire_traps_dict, spikes_traps_dict, darts_traps_dict]
    for d in dictionaries:
        for i in range(6):
            for j in range(6):
                d[i, j] = None

    while cw_pos != ck_pos:
        i, j = cw_pos
        received_perceptions = get_perceptions(monster_eliminated, board, i, j)
        print(f'Perceptions: {received_perceptions}')
        monster_dict, exit_dict, fire_traps_dict, spikes_traps_dict, darts_traps_dict = KB(board, i, j, received_perceptions, monster_dict, exit_dict, fire_traps_dict, spikes_traps_dict, darts_traps_dict)
        print_boards(board, i, j, monster_dict, exit_dict, fire_traps_dict, spikes_traps_dict, darts_traps_dict, False, monster_eliminated)

        move = get_user_move()
        if move == 'up' and i > 0:
            cw_pos = (i-1, j)
        elif move == 'down' and i < 5:
            cw_pos = (i+1, j)
        elif move == 'left' and j > 0:
            cw_pos = (i, j-1)
        elif move == 'right' and j < 5:
            cw_pos = (i, j+1)
        elif move == 'shoot' and not has_shot:
            shoot_direction = input("Enter direction to shoot (up, down, left, right): ").strip().lower()
            while shoot_direction not in ['up', 'down', 'left', 'right']:
                print("Invalid direction. Please enter 'up', 'down', 'left', or 'right'.")
                shoot_direction = input("Enter direction to shoot (up, down, left, right): ").strip().lower()
            shoot(cw_pos, shoot_direction, board, monster_dict)
            has_shot = True
            continue
        else:
            print("Invalid move or no ammunition left. Try again.")
            continue

        if 'M' in board[cw_pos[0]][cw_pos[1]]:
            print("You have encountered the monster and been defeated! Game over.")
            sys.exit()

        if fire_traps_dict[cw_pos] == 'T?' or spikes_traps_dict[cw_pos] == 'T?' or darts_traps_dict[cw_pos] == 'T?':
            print("You have fallen into a trap! Game over.")
            sys.exit()

    print("YOU HAVE FOUND CORONEL KURTZ")
    coronel_encontrado = True
    exit_pos = find_s_coordinates(board)
    while cw_pos != exit_pos and coronel_encontrado:
        i, j = cw_pos
        received_perceptions = get_perceptions(monster_eliminated, board, i, j)
        print(f'Perceptions: {received_perceptions}')
        monster_dict, exit_dict, fire_traps_dict, spikes_traps_dict, darts_traps_dict = KB(board, i, j, received_perceptions, monster_dict, exit_dict, fire_traps_dict, spikes_traps_dict, darts_traps_dict)
        print_boards(board, i, j, monster_dict, exit_dict, fire_traps_dict, spikes_traps_dict, darts_traps_dict, True, monster_eliminated)

        move = get_user_move()
        if move == 'up' and i > 0:
            cw_pos = (i-1, j)
        elif move == 'down' and i < 5:
            cw_pos = (i+1, j)
        elif move == 'left' and j > 0:
            cw_pos = (i, j-1)
        elif move == 'right' and j < 5:
            cw_pos = (i, j+1)
        elif move == 'shoot' and not has_shot:
            shoot_direction = input("Enter direction to shoot (up, down, left, right): ").strip().lower()
            while shoot_direction not in ['up', 'down', 'left', 'right']:
                print("Invalid direction. Please enter 'up', 'down', 'left', or 'right'.")
                shoot_direction = input("Enter direction to shoot (up, down, left, right): ").strip().lower()
            shoot(cw_pos, shoot_direction, board, monster_dict)
            has_shot = True
            continue
        else:
            print("Invalid move or no ammunition left. Try again.")
            continue

        if 'M' in board[cw_pos[0]][cw_pos[1]]:
            print("You have encountered the monster and been defeated! Game over.")
            sys.exit()

        if fire_traps_dict[cw_pos] == 'T?' or spikes_traps_dict[cw_pos] == 'T?' or darts_traps_dict[cw_pos] == 'T?':
            print("You have fallen into a trap! Game over.")
            sys.exit()

    received_perceptions = get_perceptions(monster_eliminated, board, cw_pos[0], cw_pos[1])
    print(f'Perceptions: {received_perceptions}')
    monster_dict, exit_dict, fire_traps_dict, spikes_traps_dict, darts_traps_dict = KB(board, cw_pos[0], cw_pos[1], received_perceptions, monster_dict, exit_dict, fire_traps_dict, spikes_traps_dict, darts_traps_dict)
    print_boards(board, cw_pos[0], cw_pos[1], monster_dict, exit_dict, fire_traps_dict, spikes_traps_dict, darts_traps_dict, True, monster_eliminated)

    if 'S' in board[cw_pos[0]][cw_pos[1]]:
        print('YOU ARE ON THE EXIT. YOU HAVE SUCCESSFULLY ESCAPED\n\n')
        for key in exit_dict.keys():
            exit_dict[key] = "SAFE"
        print_boards(board, cw_pos[0], cw_pos[1], monster_dict, exit_dict, fire_traps_dict, spikes_traps_dict, darts_traps_dict, True, monster_eliminated)

    print_generated_board(initial_board)

def shoot(cw_pos, direction, board, monster_dict):
    i, j = cw_pos
    target_pos = None
    if direction == 'up' and i > 0:
        target_pos = (i-1, j)
    elif direction == 'down' and i < 5:
        target_pos = (i+1, j)
    elif direction == 'left' and j > 0:
        target_pos = (i, j-1)
    elif direction == 'right' and j < 5:
        target_pos = (i, j+1)

    if target_pos and 'M' in board[target_pos[0]][target_pos[1]]:
        print("You shot the monster and it has been eliminated!")
        eliminate_monster(monster_dict, board, target_pos)
    else:
        print("You missed! The monster is still out there.")

def eliminate_monster(monster_dict, board, target_pos):
    for key in monster_dict.keys():
        monster_dict[key] = "SAFE"
    print("All monster probabilities set to 0.")
    board[target_pos[0]][target_pos[1]].remove("M")

if __name__ == "__main__":
    main_3()
