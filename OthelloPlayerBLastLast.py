import time
from socket import *
import copy


WEIGHTS = [
    [120, -20,  20,   5,   5,  20, -20, 120], 
    [-20, -80,  -5,  -5,  -5,  -5, -80, -20], 
    [ 20,  -5,  15,   3,   3,  15,  -5,  20],
    [  5,  -5,   3,   3,   3,   3,  -5,   5],
    [  5,  -5,   3,   3,   3,   3,  -5,   5],
    [ 20,  -5,  15,   3,   3,  15,  -5,  20],
    [-20, -80,  -5,  -5,  -5,  -5, -80, -20],
    [120, -20,  20,   5,   5,  20, -20, 120]
]

dirs = ((-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1))
stone = 'B'  
enemy = 'W'  


# [네트워크 및 보드 기본 헬퍼 함수들](기본적으로 주어진 함수)
def toByteString(board): 
    strBoard = ""
    for line in board:
        strBoard += ''.join(line)
    return strBoard.encode()

def toList(strBoard): 
    tempStr = strBoard.decode()
    board2 = []
    for i in range(8):
        board2.append(list(tempStr[i*8:i*8+8]))
    return board2

def CountStone(board): 
    wCount = 0
    bCount = 0
    for line in board:
        wCount += line.count('W')
        bCount += line.count('B')
    return (wCount, bCount)

def ChangeStone(board, i, j, di, dj, current_stone, current_enemy):
    n = 1
    while 0 <= i + di*n < 8 and 0 <= j + dj*n < 8 and board[i + di*n][j + dj*n] == current_enemy:
        board[i + di*n][j + dj*n] = current_stone
        n += 1
    return

def Changable(board, i, j, di, dj, current_stone):
    n = 1
    while 0 <= i + di*n < 8 and 0 <= j + dj*n < 8:
        if board[i + di*n][j + dj*n] == current_stone:
            return True
        if board[i + di*n][j + dj*n] == ' ':
            return False
        n += 1
    return False

def UpdateBoard(board, i, j, current_stone):
    current_enemy = 'W' if current_stone == 'B' else 'B'
    board[i][j] = current_stone
    for d in dirs:
        di = d[0]
        dj = d[1]
        if 0 <= i + di < 8 and 0 <= j + dj < 8 and board[i + di][j + dj] == current_enemy and Changable(board, i, j, di, dj, current_stone):
            ChangeStone(board, i, j, di, dj, current_stone, current_enemy)

def get_valid_moves(board, current_stone):
    moves = []
    current_enemy = 'W' if current_stone == 'B' else 'B'
    
    for i in range(8):
        for j in range(8):
            if board[i][j] != ' ':
                continue
            for d in dirs:
                di, dj = d
                if 0 <= i + di < 8 and 0 <= j + dj < 8 and board[i + di][j + dj] == current_enemy:
                    if Changable(board, i, j, di, dj, current_stone):
                        moves.append((i, j))
                        break
    return moves

#가치 평가
def evaluate_board(board, my_color):
    opponent_color = 'W' if my_color == 'B' else 'B'
    
    empty_spots = sum(line.count(' ') for line in board)
    
    if empty_spots <= 10:
        (w_count, b_count) = CountStone(board)
        if my_color == 'B':
            return b_count - w_count 
        else:
            return w_count - b_count

    my_score = 0
    op_score = 0
    
    for r in range(8):
        for c in range(8):
            if board[r][c] == my_color:
                my_score += WEIGHTS[r][c]
            elif board[r][c] == opponent_color:
                op_score += WEIGHTS[r][c]
    
    position_score = my_score - op_score

    my_moves = len(get_valid_moves(board, my_color))
    op_moves = len(get_valid_moves(board, opponent_color))
    mobility_score = (my_moves - op_moves) * 15 
    
    return position_score + mobility_score 

#미니맥스
def minimax(board, depth, alpha, beta, maximizing_player, current_stone):
    valid_moves = get_valid_moves(board, current_stone) 
    
    valid_moves.sort(key=evaluate_move_priority, reverse=True)
    
    if depth == 0 or not valid_moves:
        return evaluate_board(board, stone) 

    next_stone = 'W' if current_stone == 'B' else 'B'

    if maximizing_player:
        max_eval = -float('inf')
        for move in valid_moves:
            temp_board = copy.deepcopy(board)
            UpdateBoard(temp_board, move[0], move[1], current_stone)
            eval_score = minimax(temp_board, depth - 1, alpha, beta, False, next_stone)
            
            max_eval = max(max_eval, eval_score) 
            alpha = max(alpha, eval_score) 
            
            if beta <= alpha:
                break
        return max_eval

    else:
        min_eval = float('inf')
        for move in valid_moves:
            temp_board = copy.deepcopy(board)
            UpdateBoard(temp_board, move[0], move[1], current_stone)
            eval_score = minimax(temp_board, depth - 1, alpha, beta, True, next_stone)
            
            min_eval = min(min_eval, eval_score) 
            beta = min(beta, eval_score) 
            
            if beta <= alpha:
                break
        return min_eval
    
def evaluate_move_priority(move):
    r, c = move
    if WEIGHTS[r][c] == 120: return 1000  
    if WEIGHTS[r][c] < 0: return -1000 
    return WEIGHTS[r][c]

def GetNextPosition(board):
    best_score = -float('inf')
    best_move = (-1, -1)
    
    empty_spots = sum(line.count(' ') for line in board)
    
    if empty_spots <= 10:
        search_depth = empty_spots
    else:
        search_depth = 4 

    valid_moves = get_valid_moves(board, stone)
    valid_moves.sort(key=evaluate_move_priority, reverse=True) 
    
    if not valid_moves:
        return (-1, -1), 0

    for move in valid_moves:
        temp_board = copy.deepcopy(board)
        UpdateBoard(temp_board, move[0], move[1], stone)
        
        score = minimax(temp_board, search_depth, -float('inf'), float('inf'), False, enemy)
        
        if score > best_score:
            best_score = score
            best_move = move
            
    return best_move, best_score

if __name__ == "__main__":
    sock = socket(AF_INET, SOCK_STREAM)
    try:
        sock.connect(('127.0.0.1', 10000))
        print("서버에 연결되었습니다.")
    except:
        print("서버 연결 실패. 서버 프로그램을 먼저 실행하세요.")
        exit()

    while True:
        try:
            sb = sock.recv(1000)
            if not sb:
                break
            
            board = toList(sb)
            
            print("\n[Current Board]")
            for line in board:
                print(line)
                
            start_time = time.time()
            (i, j), score = GetNextPosition(board)
            end_time = time.time()
            
            val = str(i) + ", " + str(j)
            print(f"AI 선택: ({i}, {j}) | 예상 점수: {score} | 계산 시간: {end_time - start_time:.4f}초")
            
            sock.send(val.encode())
            
        except Exception as e:
            print(f"에러 발생: {e}")
            break
    sock.close()