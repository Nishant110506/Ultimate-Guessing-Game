import tkinter as tk
from tkinter import messagebox, ttk
import random
import json
import requests
from datetime import datetime

class UniversalGuessingGame:
    def __init__(self, root):
        self.root = root
        self.root.title("🎮 Ultimate Guessing Game")
        self.root.geometry("600x500")
        self.root.resizable(False, False)
        self.root.config(bg="#1e1e1e")
        
        # Game state
        self.current_game = None
        self.game_history = []
        
        # Common fonts and colors
        self.styles = {
            "title_font": ("Arial", 20, "bold"),
            "subtitle_font": ("Arial", 13),
            "button_font": ("Arial", 13, "bold"),
            "feedback_font": ("Arial", 13),
            "bg_color": "#1e1e1e",
            "fg_color": "#ffffff",
            "accent_color": "#ff6b35",
            "success_color": "#4CAF50",
            "warning_color": "#FF9800",
            "error_color": "#f44336"
        }
        
        # Word database (can be expanded or loaded from file)
        self.word_categories = {
            "Animals": ["elephant", "giraffe", "kangaroo", "penguin", "dolphin", "butterfly", "rhinoceros"],
            "Countries": ["canada", "japan", "brazil", "egypt", "australia", "germany", "india"],
            "Technology": ["computer", "algorithm", "database", "network", "software", "hardware", "internet"],
            "Food": ["pizza", "spaghetti", "chocolate", "sandwich", "avocado", "pineapple", "hamburger"],
            "Sports": ["basketball", "football", "tennis", "swimming", "volleyball", "baseball", "cricket"]
        }
        
        self.difficulty_levels = {
            "Easy": {"range": (1, 20), "attempts": 8, "word_length": (3, 5), "hints": 3},
            "Medium": {"range": (1, 50), "attempts": 7, "word_length": (5, 7), "hints": 2},
            "Hard": {"range": (1, 100), "attempts": 6, "word_length": (7, 10), "hints": 1},
            "Expert": {"range": (1, 200), "attempts": 5, "word_length": (10, 15), "hints": 0}
        }
        
        self.setup_main_menu()

    def clear_screen(self):
        """Efficiently clear all widgets"""
        for widget in self.root.winfo_children():
            widget.destroy()

    def create_styled_button(self, text, command, **kwargs):
        """Create consistently styled buttons"""
        defaults = {
            "font": self.styles["button_font"],
            "bg": self.styles["accent_color"],
            "fg": self.styles["fg_color"],
            "relief": "raised",
            "bd": 0,
            "padx": 20,
            "pady": 10,
            "cursor": "hand2"
        }
        defaults.update(kwargs)
        return tk.Button(self.root, text=text, command=command, **defaults)

    def create_label(self, text, **kwargs):
        """Create consistently styled labels"""
        defaults = {
            "bg": self.styles["bg_color"],
            "fg": self.styles["fg_color"],
            "font": self.styles["subtitle_font"]
        }
        defaults.update(kwargs)
        return tk.Label(self.root, text=text, **defaults)

    def setup_main_menu(self):
        """Main menu to choose game type"""
        self.clear_screen()
        self.current_game = None
        
        # Title
        self.create_label("🎮 Ultimate Guessing Game", font=self.styles["title_font"]).pack(pady=30)
        
        # Game selection
        self.create_label("Choose Your Game Mode:", font=("Arial", 14, "bold")).pack(pady=20)
        
        # Game buttons
        self.create_styled_button("🔢 Number Guessing Game", 
                                command=self.setup_number_game_menu).pack(pady=10)
        
        self.create_styled_button("📝 Word Guessing Game", 
                                command=self.setup_word_game_menu).pack(pady=10)
        
        # Game history button
        self.create_styled_button("📊 Game History", 
                                command=self.show_game_history,
                                bg="#6a11cb").pack(pady=20)

    # NUMBER GAME SECTION
    def setup_number_game_menu(self):
        """Setup number game difficulty selection"""
        self.clear_screen()
        self.current_game = "number"
        
        self.create_label("🔢 Number Guessing Game", font=self.styles["title_font"]).pack(pady=20)
        self.create_label("Choose Difficulty Level:").pack(pady=15)
        
        for difficulty, config in self.difficulty_levels.items():
            low, high = config["range"]
            attempts = config["attempts"]
            self.create_styled_button(
                f"{difficulty} ({low}–{high}) - {attempts} attempts",
                command=lambda l=low, h=high, a=attempts: self.start_number_game(l, h, a)
            ).pack(pady=5)
        
        self.create_styled_button("🔙 Back to Main Menu", 
                                command=self.setup_main_menu,
                                bg="#666666").pack(pady=20)

    def start_number_game(self, low, high, attempts):
        """Start number guessing game"""
        self.clear_screen()
        
        self.number_game_state = {
            "low": low,
            "high": high,
            "attempts_left": attempts,
            "secret": random.randint(low, high),
            "previous_guesses": [],
            "start_time": datetime.now()
        }
        
        # Game info
        self.create_label(f"🔢 I'm thinking of a number between {low} and {high}", 
                         font=("Arial", 13, "bold")).pack(pady=15)
        self.create_label(f"🎯 Attempts remaining: {attempts}").pack()
        
        # Input field
        self.guess_entry = tk.Entry(self.root, font=("Arial", 14), justify="center", width=15)
        self.guess_entry.pack(pady=15)
        self.guess_entry.focus()
        self.guess_entry.bind('<Return>', lambda e: self.check_number_guess())
        
        # Buttons
        button_frame = tk.Frame(self.root, bg=self.styles["bg_color"])
        button_frame.pack(pady=10)
        
        self.create_styled_button("Guess", command=self.check_number_guess).pack(in_=button_frame, side=tk.LEFT, padx=5)
        self.create_styled_button("💡 Hint", command=self.give_number_hint, bg="#FF9800").pack(in_=button_frame, side=tk.LEFT, padx=5)
        self.create_styled_button("🔙 Menu", command=self.setup_main_menu, bg="#666666").pack(in_=button_frame, side=tk.LEFT, padx=5)
        
        # Feedback area
        self.feedback_label = self.create_label("", font=self.styles["feedback_font"])
        self.feedback_label.pack(pady=10)
        
        self.guesses_label = self.create_label("", font=("Arial", 10))
        self.guesses_label.pack()

    def check_number_guess(self):
        """Validate and process number guess"""
        guess_text = self.guess_entry.get().strip()
        
        if not guess_text.isdigit():
            self.show_feedback("⚠ Please enter a valid number!", self.styles["error_color"])
            return
        
        guess = int(guess_text)
        state = self.number_game_state
        
        if guess < state["low"] or guess > state["high"]:
            self.show_feedback(f"Number must be between {state['low']} and {state['high']}!", self.styles["error_color"])
            return
        
        if guess in state["previous_guesses"]:
            self.show_feedback("You already guessed that number! 🤔", self.styles["warning_color"])
            return
        
        state["previous_guesses"].append(guess)
        state["attempts_left"] -= 1
        
        if guess == state["secret"]:
            self.number_game_win()
        else:
            self.handle_number_wrong_guess(guess)

    def handle_number_wrong_guess(self, guess):
        """Handle incorrect number guess"""
        state = self.number_game_state
        hint = "📉 Too low!" if guess < state["secret"] else "📈 Too high!"
        
        if state["attempts_left"] <= 0:
            self.number_game_lose()
        else:
            self.show_feedback(f"{hint} {state['attempts_left']} attempts remaining", self.styles["warning_color"])
            self.update_guesses_display()
        
        self.guess_entry.delete(0, tk.END)

    def give_number_hint(self):
        """Provide hint for number game"""
        state = self.number_game_state
        secret = state["secret"]
        
        hints = [
            f"The number is {'even' if secret % 2 == 0 else 'odd'}",
            f"The number is between {max(state['low'], secret-10)} and {min(state['high'], secret+10)}",
            f"The sum of digits is {sum(int(d) for d in str(secret))}",
            f"It's closer to {state['low'] if secret < (state['low'] + state['high']) // 2 else state['high']}"
        ]
        
        self.show_feedback(f"💡 Hint: {random.choice(hints)}", "#4FC3F7")

    def number_game_win(self):
        """Handle number game win"""
        time_taken = datetime.now() - self.number_game_state["start_time"]
        messagebox.showinfo("🎉 Congratulations!", 
                          f"You guessed it! The number was {self.number_game_state['secret']}!\n"
                          f"Time taken: {time_taken.seconds} seconds\n"
                          f"Attempts used: {len(self.number_game_state['previous_guesses'])}")
        self.record_game_result("Number", "Win", len(self.number_game_state["previous_guesses"]))
        self.setup_number_game_menu()

    def number_game_lose(self):
        """Handle number game loss"""
        messagebox.showerror("💔 Game Over", 
                           f"The number was {self.number_game_state['secret']}!\n"
                           f"Better luck next time!")
        self.record_game_result("Number", "Lose", len(self.number_game_state["previous_guesses"]))
        self.setup_number_game_menu()

    # WORD GAME SECTION
    def setup_word_game_menu(self):
        """Setup word game category selection"""
        self.clear_screen()
        self.current_game = "word"
        
        self.create_label("📝 Word Guessing Game", font=self.styles["title_font"]).pack(pady=20)
        self.create_label("Choose Category:").pack(pady=15)
        
        for category in self.word_categories.keys():
            self.create_styled_button(
                f"{category} 📁",
                command=lambda c=category: self.start_word_game(c)
            ).pack(pady=5)
        
        self.create_styled_button("🔙 Back to Main Menu", 
                                command=self.setup_main_menu,
                                bg="#666666").pack(pady=20)

    def start_word_game(self, category):
        """Start word guessing game"""
        self.clear_screen()
        
        # Select word based on category
        available_words = self.word_categories[category]
        self.selected_word = random.choice(available_words).upper()
        
        # Initialize game state
        self.word_game_state = {
            "category": category,
            "attempts_left": 7,
            "guessed_letters": set(),
            "correct_letters": set(),
            "hints_used": 0,
            "max_hints": 2,
            "start_time": datetime.now()
        }
        
        # Display
        self.create_label(f"📁 Category: {category}", font=("Arial", 14, "bold")).pack(pady=10)
        self.create_label(f"🎯 Attempts left: {self.word_game_state['attempts_left']}").pack()
        
        # Word display
        self.word_display = self.create_label("", font=("Courier", 18, "bold"))
        self.word_display.pack(pady=20)
        self.update_word_display()
        
        # Input
        self.letter_entry = tk.Entry(self.root, font=("Arial", 14), justify="center", width=5)
        self.letter_entry.pack(pady=10)
        self.letter_entry.focus()
        self.letter_entry.bind('<Return>', lambda e: self.check_letter_guess())
        
        # Buttons
        button_frame = tk.Frame(self.root, bg=self.styles["bg_color"])
        button_frame.pack(pady=10)
        
        self.create_styled_button("Guess Letter", command=self.check_letter_guess).pack(in_=button_frame, side=tk.LEFT, padx=5)
        self.create_styled_button("💡 Get Hint", command=self.give_word_hint, bg="#FF9800").pack(in_=button_frame, side=tk.LEFT, padx=5)
        self.create_styled_button("🔙 Menu", command=self.setup_main_menu, bg="#666666").pack(in_=button_frame, side=tk.LEFT, padx=5)
        
        # Feedback
        self.word_feedback = self.create_label("", font=self.styles["feedback_font"])
        self.word_feedback.pack(pady=10)
        
        self.used_letters_label = self.create_label("", font=("Arial", 10))
        self.used_letters_label.pack()

    def update_word_display(self):
        """Update the displayed word with blanks and guessed letters"""
        display = []
        for letter in self.selected_word:
            if letter in self.word_game_state["correct_letters"] or letter == " ":
                display.append(letter)
            else:
                display.append("_")
        self.word_display.config(text=" ".join(display))

    def check_letter_guess(self):
        """Validate and process letter guess"""
        guess = self.letter_entry.get().strip().upper()
        
        if len(guess) != 1 or not guess.isalpha():
            self.show_word_feedback("Please enter a single letter! 🔤", self.styles["error_color"])
            return
        
        state = self.word_game_state
        
        if guess in state["guessed_letters"]:
            self.show_word_feedback("You already guessed that letter! 🤔", self.styles["warning_color"])
            return
        
        state["guessed_letters"].add(guess)
        
        if guess in self.selected_word:
            state["correct_letters"].add(guess)
            self.show_word_feedback(f"Good guess! ✅ '{guess}' is in the word!", self.styles["success_color"])
            if self.check_word_win():
                self.word_game_win()
        else:
            state["attempts_left"] -= 1
            self.show_word_feedback(f"Sorry! ❌ '{guess}' is not in the word.", self.styles["error_color"])
            if state["attempts_left"] <= 0:
                self.word_game_lose()
        
        self.update_word_display()
        self.update_used_letters()
        self.letter_entry.delete(0, tk.END)

    def give_word_hint(self):
        """Provide hint for word game"""
        state = self.word_game_state
        
        if state["hints_used"] >= state["max_hints"]:
            self.show_word_feedback("No more hints available! 😅", self.styles["warning_color"])
            return
        
        # Find unguessed letters
        unguessed = [letter for letter in self.selected_word if letter not in state["correct_letters"]]
        if unguessed:
            hint_letter = random.choice(unguessed)
            state["correct_letters"].add(hint_letter)
            state["hints_used"] += 1
            self.show_word_feedback(f"💡 Hint: The letter '{hint_letter}' is in the word!", "#4FC3F7")
            self.update_word_display()
            
            if self.check_word_win():
                self.word_game_win()

    def check_word_win(self):
        """Check if word has been completely guessed"""
        return all(letter in self.word_game_state["correct_letters"] or letter == " " 
                  for letter in self.selected_word)

    def word_game_win(self):
        """Handle word game win"""
        time_taken = datetime.now() - self.word_game_state["start_time"]
        messagebox.showinfo("🎉 Fantastic!", 
                          f"You guessed the word: {self.selected_word.title()}!\n"
                          f"Time taken: {time_taken.seconds} seconds\n"
                          f"Hints used: {self.word_game_state['hints_used']}")
        self.record_game_result("Word", "Win", len(self.word_game_state["guessed_letters"]))
        self.setup_word_game_menu()

    def word_game_lose(self):
        """Handle word game loss"""
        messagebox.showerror("💔 Game Over", 
                           f"The word was: {self.selected_word.title()}!\n"
                           f"Try again with a new word!")
        self.record_game_result("Word", "Lose", len(self.word_game_state["guessed_letters"]))
        self.setup_word_game_menu()

    def update_used_letters(self):
        """Update display of used letters"""
        used = sorted(self.word_game_state["guessed_letters"] - self.word_game_state["correct_letters"])
        if used:
            self.used_letters_label.config(text=f"Wrong letters: {', '.join(used)}")

    # COMMON UTILITIES
    def show_feedback(self, message, color):
        """Show feedback for number game"""
        self.feedback_label.config(text=message, fg=color)

    def show_word_feedback(self, message, color):
        """Show feedback for word game"""
        self.word_feedback.config(text=message, fg=color)

    def update_guesses_display(self):
        """Update number game guesses display"""
        if self.number_game_state["previous_guesses"]:
            self.guesses_label.config(
                text=f"Previous guesses: {', '.join(map(str, sorted(self.number_game_state['previous_guesses'])))}"
            )

    def record_game_result(self, game_type, result, attempts):
        """Record game results to history"""
        self.game_history.append({
            "game_type": game_type,
            "result": result,
            "attempts": attempts,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })

    def show_game_history(self):
        """Display game history"""
        history_window = tk.Toplevel(self.root)
        history_window.title("Game History 📊")
        history_window.geometry("400x300")
        history_window.config(bg=self.styles["bg_color"])
        
        tk.Label(history_window, text="📊 Game History", 
                font=self.styles["title_font"], bg=self.styles["bg_color"], fg=self.styles["fg_color"]).pack(pady=10)
        
        if not self.game_history:
            tk.Label(history_window, text="No games played yet!", 
                    bg=self.styles["bg_color"], fg=self.styles["fg_color"]).pack(pady=20)
        else:
            history_text = tk.Text(history_window, height=15, width=50, bg="#2e2e2e", fg="white")
            history_text.pack(pady=10, padx=10)
            
            for game in self.game_history[-10:]:  # Show last 10 games
                history_text.insert(tk.END, 
                                  f"{game['timestamp']} - {game['game_type']}: {game['result']} "
                                  f"({game['attempts']} attempts)\n")
            history_text.config(state=tk.DISABLED)

def main():
    root = tk.Tk()
    game = UniversalGuessingGame(root)
    root.mainloop()

if __name__ == "__main__":
    main()