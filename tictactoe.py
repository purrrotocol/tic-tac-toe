import os      # Used only for os.system("") so ANSI colors work on Windows.
import random  # Used so the AI can pick a random free corner or side.

# ANSI escape code that restores the terminal back to its default colors.
RESET = "\033[0m"

# Color themes stored in a dictionary so switching between dark and light is easy.
THEMES = {
    "dark": {
        "name": "Dark",
        "bg_text": "\033[40m\033[97m",   # Black background, bright white text
        "x_color": "\033[96m",           # Bright cyan for X (player)
        "o_color": "\033[93m",           # Bright yellow for O (AI)
    },
    "light": {
        "name": "Light",
        "bg_text": "\033[107m\033[30m",  # White background, black text
        "x_color": "\033[34m",           # Blue for X (player)
        "o_color": "\033[31m",           # Red for O (AI)
    },
}


def enable_colors():
    # Calling os.system("") turns on ANSI color support in Windows terminals.
    os.system("")


def apply_theme(theme_name):
    # Paint the screen with the selected theme's background and text colors.
    theme = THEMES[theme_name]
    print(theme["bg_text"] + "\033[2J\033[H", end="")


def reset_colors():
    # Restore the terminal's normal colors so they do not stay changed on exit.
    print(RESET, end="")


def format_spot(spot, theme):
    # Color X and O differently, then switch back to the theme's normal colors
    # so the background color does not break on the rest of the board.
    if spot == "X":
        return theme["x_color"] + spot + theme["bg_text"]
    if spot == "O":
        return theme["o_color"] + spot + theme["bg_text"]
    return spot


def print_board(board, theme):
    # Draw the 3x3 board row by row with divider lines between rows.
    print()
    for row_start in range(0, 9, 3):
        left = format_spot(board[row_start], theme)
        middle = format_spot(board[row_start + 1], theme)
        right = format_spot(board[row_start + 2], theme)
        print(" " + left + " | " + middle + " | " + right)
        if row_start < 6:
            print("---+---+---")
    print()


def get_player_name():
    # Ask for the player's name until they enter something that is not blank
    # and does not clash with the AI's name on the dashboard.
    while True:
        name = input("Enter your name: ").strip()
        if name == "":
            print("Name cannot be empty. Please try again.")
        elif name.lower() == "ai":
            print("Please choose a name other than AI.")
        else:
            return name


def create_stats(player_name):
    # Create a dictionary to track wins, losses, and draws for both players.
    stats = {
        player_name: {"wins": 0, "losses": 0, "draws": 0},
        "AI": {"wins": 0, "losses": 0, "draws": 0},
    }
    return stats


def update_stats(stats, player_name, result):
    # Update the scoreboard dictionary when a round ends.
    if result == "X":
        stats[player_name]["wins"] = stats[player_name]["wins"] + 1
        stats["AI"]["losses"] = stats["AI"]["losses"] + 1
    elif result == "O":
        stats["AI"]["wins"] = stats["AI"]["wins"] + 1
        stats[player_name]["losses"] = stats[player_name]["losses"] + 1
    else:
        stats[player_name]["draws"] = stats[player_name]["draws"] + 1
        stats["AI"]["draws"] = stats["AI"]["draws"] + 1


def show_dashboard(stats, player_name):
    # Print each player's total wins, losses, and draws.
    print("=== Score Dashboard ===")
    players = [(player_name, "X"), ("AI", "O")]
    for player in players:
        name = player[0]
        symbol = player[1]
        record = stats[name]
        print(
            name
            + " ("
            + symbol
            + ") -> Wins: "
            + str(record["wins"])
            + " | Losses: "
            + str(record["losses"])
            + " | Draws: "
            + str(record["draws"])
        )
    print("=======================")
    print()


def get_move(board, player_name):
    # Only strings "1" through "9" are accepted so letters, spaces, and
    # out-of-range numbers are safely rejected without crashing.
    valid_choices = ["1", "2", "3", "4", "5", "6", "7", "8", "9"]

    while True:
        choice = input(player_name + " (X), choose a spot (1-9): ").strip()

        if choice not in valid_choices:
            print("Invalid input. Please enter a whole number from 1 to 9.")
            continue

        # Lists start at index 0, so subtract 1 from the player's number.
        index = int(choice) - 1

        if board[index] == "X" or board[index] == "O":
            print("That spot is already taken. Please pick an open spot.")
            continue

        return index


def check_winner(board, symbol):
    # Every possible winning line: 3 rows, 3 columns, and 2 diagonals.
    winning_lines = [
        [0, 1, 2],  # Top row
        [3, 4, 5],  # Middle row
        [6, 7, 8],  # Bottom row
        [0, 3, 6],  # Left column
        [1, 4, 7],  # Middle column
        [2, 5, 8],  # Right column
        [0, 4, 8],  # Diagonal from top-left to bottom-right
        [2, 4, 6],  # Diagonal from top-right to bottom-left
    ]

    for line in winning_lines:
        first = line[0]
        second = line[1]
        third = line[2]
        if board[first] == symbol and board[second] == symbol and board[third] == symbol:
            return True

    return False


def is_draw(board):
    # If any spot is still a number (not X or O), the board is not full yet.
    for spot in board:
        if spot != "X" and spot != "O":
            return False
    return True


def find_winning_move(board, symbol):
    # Try placing symbol in each open spot temporarily to see if it wins.
    # Return the winning index, or -1 if no single move wins right now.
    for index in range(9):
        if board[index] != "X" and board[index] != "O":
            original_value = board[index]
            board[index] = symbol
            wins = check_winner(board, symbol)
            board[index] = original_value  # Put the board back the way it was.
            if wins:
                return index
    return -1


def ai_move(board):
    # Rule 1: Take a winning move for O if one is available.
    winning_spot = find_winning_move(board, "O")
    if winning_spot != -1:
        return winning_spot

    # Rule 2: Block the player's (X) winning move if they are about to win.
    block_spot = find_winning_move(board, "X")
    if block_spot != -1:
        return block_spot

    # Rule 3: Take the centre spot (position 5, which is index 4).
    if board[4] != "X" and board[4] != "O":
        return 4

    # Rule 4: Take a random free corner (positions 1, 3, 7, 9 -> indexes 0, 2, 6, 8).
    free_corners = []
    for corner in [0, 2, 6, 8]:
        if board[corner] != "X" and board[corner] != "O":
            free_corners.append(corner)
    if len(free_corners) > 0:
        return random.choice(free_corners)

    # Rule 5: Take a random free side (positions 2, 4, 6, 8 -> indexes 1, 3, 5, 7).
    free_sides = []
    for side in [1, 3, 5, 7]:
        if board[side] != "X" and board[side] != "O":
            free_sides.append(side)
    return random.choice(free_sides)


def ask_play_again():
    # Keep asking until the player types a clear yes or no answer.
    while True:
        answer = input("Play again? (y/n): ").strip().lower()
        if answer == "y" or answer == "yes":
            return True
        if answer == "n" or answer == "no":
            return False
        print("Please type y for yes or n for no.")


def draw_game_screen(board, player_name, theme_name, message):
    # Clear and redraw the board with the active theme and an optional status line.
    theme = THEMES[theme_name]
    apply_theme(theme_name)
    print("=== Tic Tac Toe ===")
    print(player_name + " (X) vs AI (O)")
    print_board(board, theme)
    if message != "":
        print(message)
        print()


def play_game(player_name, stats, theme_name, first_turn):
    playing = True

    while playing:
        # Start each round with positions numbered 1-9 so the player knows what to type.
        board = ["1", "2", "3", "4", "5", "6", "7", "8", "9"]
        current_turn = first_turn

        if first_turn == "X":
            status_message = player_name + " (X) starts this round."
        else:
            status_message = "AI (O) starts this round."

        draw_game_screen(board, player_name, theme_name, status_message)

        # Keep taking turns until someone wins or the board is full.
        while True:
            if current_turn == "X":
                move_index = get_move(board, player_name)
                board[move_index] = "X"
                status_message = player_name + " (X) chose spot " + str(move_index + 1) + "."
            else:
                move_index = ai_move(board)
                board[move_index] = "O"
                status_message = "AI (O) chose spot " + str(move_index + 1) + "."

            # Redraw the board right after each move.
            draw_game_screen(board, player_name, theme_name, status_message)

            if check_winner(board, current_turn):
                if current_turn == "X":
                    print(player_name + " (X) wins! Great job!")
                else:
                    print("AI (O) wins! Better luck next time.")
                print()
                update_stats(stats, player_name, current_turn)
                show_dashboard(stats, player_name)
                break

            if is_draw(board):
                print("It's a draw!")
                print()
                update_stats(stats, player_name, "draw")
                show_dashboard(stats, player_name)
                break

            # Switch turns between player and AI.
            if current_turn == "X":
                current_turn = "O"
            else:
                current_turn = "X"

        # Swap who goes first next round so turns stay fair across games.
        if first_turn == "X":
            first_turn = "O"
        else:
            first_turn = "X"

        playing = ask_play_again()

    # Return the updated first_turn so it keeps alternating even if the user
    # goes back to the menu and starts another round later.
    return first_turn


def switch_theme(theme_name):
    # Toggle between dark and light themes.
    if theme_name == "dark":
        return "light"
    return "dark"


def show_menu(theme_name):
    # Display the main menu and return the player's choice.
    print("=== Main Menu ===")
    print("Current theme: " + THEMES[theme_name]["name"])
    print("1. Play")
    print("2. View dashboard")
    print("3. Switch theme")
    print("4. Quit")
    return input("Choose an option (1-4): ").strip()


def main():
    enable_colors()
    theme_name = "dark"
    apply_theme(theme_name)

    print("Welcome to Tic Tac Toe (You vs AI)!")
    print()
    player_name = get_player_name()
    stats = create_stats(player_name)
    first_turn = "X"  # Player starts the very first round.

    apply_theme(theme_name)
    print("Welcome, " + player_name + "! You are X and the AI is O.")
    print()

    while True:
        choice = show_menu(theme_name)

        if choice == "1":
            first_turn = play_game(player_name, stats, theme_name, first_turn)
            apply_theme(theme_name)
        elif choice == "2":
            apply_theme(theme_name)
            show_dashboard(stats, player_name)
        elif choice == "3":
            theme_name = switch_theme(theme_name)
            apply_theme(theme_name)
            print("Theme switched to " + THEMES[theme_name]["name"] + " mode.")
            print()
        elif choice == "4":
            reset_colors()
            print()
            print("Thanks for playing, " + player_name + "! Goodbye.")
            break
        else:
            print()
            print("Invalid choice. Please enter 1, 2, 3, or 4.")
            print()


# Run the game when this file is executed directly.
if __name__ == "__main__":
    main()
