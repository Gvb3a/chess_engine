from game import Game
from evaluation import evaluate_board

def main():
    game = Game()
    history = []

    while True:
        print(game.board) # __str__ в game
        if not game.all_legal_moves():
            if game.is_in_check():
                winner = 'black' if game.turn == 'white' else 'white'
                print(f'{winner.capitalize()} won')
            else:
                print('Draw')
            break

        try:
            move = input(f'{game.turn}> ').strip().lower()
        except EOFError:
            break

        if move in ('q', 'quit', 'exit'):
            break

        try:
            old_turn = game.turn
            game.move_in_notation(move)
            history.append(f'{len(history) + 1}. {old_turn}: {move}')
        except ValueError as error:
            last_error = str(error)


if __name__ == '__main__':
    main()
