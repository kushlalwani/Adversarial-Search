BOARD_SIZE = 6
P1 = "A"
P2 = "B"
DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]

# use colors to represent the different players in terminal
COLOR_ALPHA = "\033[34m"   # blue
COLOR_BRAVO = "\033[32m"   # green
COLOR_RESET = "\033[0m"

MAX_DEPTH = 5

# read the input of the board
def read_value_board(path="input.txt"):
    with open(path) as f:
        return [[int(x) for x in line.split(",")] for line in f]

# Creates the empty board that shows the onwer of each square
def empty_board():
    board = []
    for _ in range(BOARD_SIZE):
        board.append([None] * BOARD_SIZE)
    return board

# check is a certain move is valid; in bounds of the board limits
def in_bounds(r, c):
    return 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE

# Checks if all squares in the board are owned by players
def board_full(board):
    for row in board:
        for cell in row:
            if cell is None:
                return False
    return True


def pos_label(r, c):
    letters = ['A', 'B', 'C', 'D', 'E', 'F']
    return "[" + letters[r] + "," + str(c + 1) + "]"

# generator function for the possible moves of each player
def generate_moves(player, owner):
    moves = []
    for r in range(BOARD_SIZE):
        for c in range(BOARD_SIZE):
            cell = owner[r][c]
            if cell is None:
                moves.append(("DEPLOY", r, c))
            elif cell == player:
                for dr, dc in DIRECTIONS:
                    nr = r + dr
                    nc = c + dc
                    if in_bounds(nr, nc) and owner[nr][nc] is None:
                        moves.append(("ASSAULT", r, c, nr, nc))
    return moves

# actually carry out the proposed move
def apply_move(player, move, owner, scores, values):
    new_owner = [row[:] for row in owner]
    a, b = scores

    if move[0] == "DEPLOY":
        _, r, c = move
        new_owner[r][c] = player
        val = values[r][c]
        if player == P1:
            a += val
        else:
            b += val
    else:
        _, _, _, tr, tc = move
        new_owner[tr][tc] = player
        val = values[tr][tc]
        if player == P1:
            a += val
        else:
            b += val

        for dr, dc in DIRECTIONS:
            nr = tr + dr
            nc = tc + dc
            if in_bounds(nr, nc):
                owner_here = new_owner[nr][nc]
                if owner_here is not None and owner_here != player:
                    v2 = values[nr][nc]
                    new_owner[nr][nc] = player
                    if player == P1:
                        a += v2
                        b -= v2
                    else:
                        b += v2
                        a -= v2

    return new_owner, (a, b)


def evaluate(scores):
    return scores[0] - scores[1]

# use the minimax with pruning to evaluate possible moves
def minimax(player, owner, scores, values, depth, alpha, beta):
    if depth == 0 or board_full(owner):
        return evaluate(scores), None
    moves = generate_moves(player, owner)
    if not moves:
        other = P2 if player == P1 else P1
        return minimax(other, owner, scores, values, depth - 1, alpha, beta)
    if player == P1:
        best_val, best_move = float("-inf"), None
        for mv in moves:
            new_owner, new_scores = apply_move(player, mv, owner, scores, values)
            val, _ = minimax(P2, new_owner, new_scores, values, depth - 1, alpha, beta)
            if val > best_val:
                best_val, best_move = val, mv
            alpha = max(alpha, best_val)
            if beta <= alpha: 
                break
        return best_val, best_move
    else:
        best_val, best_move = float("inf"), None
        for mv in moves:
            new_owner, new_scores = apply_move(player, mv, owner, scores, values)
            val, _ = minimax(P1, new_owner, new_scores, values, depth - 1, alpha, beta)
            if val < best_val:
                best_val, best_move = val, mv
            beta = min(beta, best_val)
            if beta <= alpha: break
        return best_val, best_move


def print_board(owner, values):
    print("<")
    for r in range(BOARD_SIZE):
        row = []
        for c in range(BOARD_SIZE):
            val = str(values[r][c])
            if owner[r][c] == P1:
                row.append(f"{COLOR_ALPHA}{val}{COLOR_RESET}")
            elif owner[r][c] == P2:
                row.append(f"{COLOR_BRAVO}{val}{COLOR_RESET}")
            else:
                row.append(val)
        print(",".join(row))
    print(">")


def action_to_text(move, values):
    if move[0] == "DEPLOY":
        _, r, c = move
        return f"Strategic Deployment on {pos_label(r,c)} (value={values[r][c]})"
    else:
        _, fr, fc, tr, tc = move
        return f"Tactical Assault from {pos_label(fr,fc)} to {pos_label(tr,tc)} (value={values[tr][tc]})"


def main():
    values = read_value_board("input.txt")
    owner = empty_board()
    scores = (0, 0)
    current, move_num = P1, 1

    while not board_full(owner):
        _, best_move = minimax(current, owner, scores, values, MAX_DEPTH, float("-inf"), float("inf"))
        owner, scores = apply_move(current, best_move, owner, scores, values)

        print(f"Move {move_num}:")
        print(f"Minimax action for team: {'Team-Alpha' if current == P1 else 'Team-Bravo'}")
        print(f"Action: {action_to_text(best_move, values)}")
        print_board(owner, values)
        print(f"Total score - Alpha: {scores[0]}")
        print(f"Total score - Bravo: {scores[1]}\n")

        current = P2 if current == P1 else P1
        move_num += 1


if __name__ == "__main__":
    main()