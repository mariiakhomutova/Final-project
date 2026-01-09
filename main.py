import tkinter as tk
from tkinter import messagebox
from random import choice
from PIL import Image, ImageTk
from words import english_wordle_list, english_words_valid

#Логика

def word_validation(word_list, word):
    left, right = 0, len(word_list) - 1
    while left <= right:
        mid = (left + right) // 2
        if word_list[mid] == word:
            return True
        if word_list[mid] < word:
            left = mid + 1
        else:
            right = mid - 1
    return False


def choose_word():
    return choice(english_wordle_list)

#Интерфейс

class Wordle2010sNostalgiaGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Wordle 2010s Edition")

        #Стартовый размер, но разрешаем ресайз
        self.root.geometry("1280x720")
        self.root.minsize(400, 300)
        self.root.resizable(True, True)

        self.colors = {
            "accent_1": "#FF6B9D",
            "accent_2": "#4ECDC4",
            "accent_3": "#FFD166",
            "accent_4": "#9D65C9",
            "text": "#2A2D43",
            "correct": "#4ECDC4",
            "present": "#FFD166",
            "absent": "#CBD5E0"
        }

        #Фон
        try:
            self.bg_image_orig = Image.open("1.png").convert("RGBA")
        except FileNotFoundError:
            messagebox.showerror("Image not found",
                                 "Файл '1.png' не найден в текущей директории.")
            self.root.destroy()
            return

        #Стартовая версия
        self._update_bg_photo(1280, 720)

        #Label с изображением
        self.bg_label = tk.Label(self.root, image=self.bg_photo)
        self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)

        #Переменные для предотвращения лишних ресайзов
        self._last_size = (1280, 720)

        #Обработчик изменения окна
        self.root.bind("<Configure>", self._on_root_configure)

        self.chosen_word = choose_word()
        self.attempts = 0
        self.current_row = 0
        self.game_over = False

        self.create_widgets()

    #Обновление PhotoImage под новые размеры
    def _update_bg_photo(self, w, h):
        if w < 1: w = 1
        if h < 1: h = 1
        bg_resized = self.bg_image_orig.resize((w, h), Image.LANCZOS)
        self.bg_photo = ImageTk.PhotoImage(bg_resized)
        self._last_size = (w, h)

    def _on_root_configure(self, event):
        w = event.width
        h = event.height
        if (w, h) != self._last_size:
            try:
                self._update_bg_photo(w, h)
                self.bg_label.configure(image=self.bg_photo)
                self.bg_label.image = self.bg_photo
            except Exception:
                pass

    #Виджеты

    def create_widgets(self):
        title_frame = tk.Frame(self.root)
        title_frame.pack(pady=10)

        tk.Label(
            title_frame,
            text="Wordle 2010s Edition",
            font=("Courier", 28, "bold"),
            fg=self.colors["accent_1"]
        ).pack()

        tk.Label(
            title_frame,
            text="KEEP CALM AND WORDLE ON",
            font=("Gill Sans", 16),
            fg=self.colors["accent_4"]
        ).pack()

        #Сетка
        self.grid_frame = tk.Frame(self.root)
        self.grid_frame.pack(pady=10)

        self.cells = []
        for r in range(6):
            row = []
            for c in range(5):
                lbl = tk.Label(
                    self.grid_frame,
                    width=3,
                    height=2,
                    font=("Helvetica", 24, "bold"),
                    relief=tk.RAISED,
                    borderwidth=3,
                    bg="white",
                    fg=self.colors["text"]
                )
                lbl.grid(row=r, column=c, padx=5, pady=5)
                row.append(lbl)
            self.cells.append(row)

        #Ввод
        input_frame = tk.Frame(self.root)
        input_frame.pack(pady=5)

        tk.Label(
            input_frame,
            text="Type a 5 letter word:",
            font=("Courier", 14, "bold"),
            fg=self.colors["accent_4"]
        ).pack(side=tk.LEFT, padx=5)

        self.entry = tk.Entry(
            input_frame,
            font=("Courier", 14, "bold"),
            width=15,
            justify=tk.CENTER
        )
        self.entry.pack(side=tk.LEFT)
        self.entry.bind("<Return>", lambda e: self.submit_guess())

        #Кнопки
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(pady=10)

        tk.Button(
            btn_frame, text="CHECK",
            command=self.submit_guess,
            bg=self.colors["accent_1"],
            fg="white",
            font=("Courier", 14, "bold"),
            padx=20
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            btn_frame, text="GIVE UP",
            command=self.give_up,
            bg=self.colors["accent_4"],
            fg="white",
            font=("Courier", 14, "bold"),
            padx=20
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            btn_frame, text="NEW GAME",
            command=self.new_game,
            bg=self.colors["accent_2"],
            fg="white",
            font=("Courier", 14, "bold"),
            padx=20
        ).pack(side=tk.LEFT, padx=5)

        #Статус
        self.status_label = tk.Label(
            self.root,
            text="New game! Enter a 5-letter English word",
            font=("Courier", 12),
            fg=self.colors["text"]
        )
        self.status_label.pack()

    #Логика

    def submit_guess(self):
        if self.game_over:
            return

        word = self.entry.get().lower().strip()

        if len(word) != 5 or not word.isalpha():
            messagebox.showwarning("OoPS", "Word must be exactly 5 letters! #CHILL")
            return

        if not word_validation(english_words_valid, word):
            messagebox.showwarning("OOPS", "Word not in dictionary! #CHILL")
            return

        self.attempts += 1

        for i, ch in enumerate(word):
            cell = self.cells[self.current_row][i]
            cell.config(text=ch.upper())

            if ch == self.chosen_word[i]:
                cell.config(bg=self.colors["correct"], fg="white")
            elif ch in self.chosen_word:
                cell.config(bg=self.colors["present"], fg="white")
            else:
                cell.config(bg=self.colors["absent"], fg="white")

        if word == self.chosen_word:
            self.game_over = True
            messagebox.showinfo("VICTORY!", f"You guessed {self.chosen_word.upper()}!")
            self.status_label.config(text="YOU WIN! #SWAG")
            return

        if self.attempts == 6:
            self.game_over = True
            messagebox.showinfo("Game Over", f"It was {self.chosen_word.upper()}")
            self.status_label.config(text="GAME OVER! #LAME")
            return

        self.current_row += 1
        self.entry.delete(0, tk.END)
        self.status_label.config(text=f"Attempt {self.attempts}/6")

    def give_up(self):
        if not self.game_over:
            self.game_over = True
            messagebox.showinfo("Gave up", f"The word was {self.chosen_word.upper()}")
            self.status_label.config(text="You gave up #BASIC")

    def new_game(self):
        self.chosen_word = choose_word()
        self.attempts = 0
        self.current_row = 0
        self.game_over = False

        for row in self.cells:
            for cell in row:
                cell.config(text="", bg="white", fg=self.colors["text"])

        self.entry.delete(0, tk.END)
        self.status_label.config(text="New game started!")


if __name__ == "__main__":
    root = tk.Tk()
    Wordle2010sNostalgiaGUI(root)
    root.mainloop()
