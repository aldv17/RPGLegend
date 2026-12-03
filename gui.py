import os
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from game import Game
from models import Character


APP_DIR = (os.path.dirname(os.path.abspath(sys.executable))
           if getattr(sys, "frozen", False)
           else os.path.dirname(os.path.abspath(__file__)))
RESOURCE_DIR = getattr(sys, "_MEIPASS", APP_DIR)
DATA_DIR = os.path.join(APP_DIR, "data")
CACHE_DIR = os.path.join(APP_DIR, "cache", "portraits")
DEFAULT_SAVE = os.path.join(DATA_DIR, "last_save.json")

BG = "#171b24"
PANEL = "#202631"
CARD = "#252e3b"
TEXT = "#e8ebf0"
MUTED = "#a0a9b8"
GOLD = "#d9b56d"
GREEN = "#75b99a"


CHARACTER_ROSTER = [
    ("Мандрівник", "Anemo", "Sword", "Мондштадт", 5, 125, 25, 6, 0.10, 95, "traveler"),
    ("Ембер", "Pyro", "Bow", "Мондштадт", 4, 105, 22, 4, 0.07, 90, "amber"),
    ("Кейя", "Cryo", "Sword", "Мондштадт", 4, 112, 23, 5, 0.09, 92, "kaeya"),
    ("Ліза", "Electro", "Catalyst", "Мондштадт", 4, 100, 24, 3, 0.06, 78, "lisa"),
    ("Барбара", "Hydro", "Catalyst", "Мондштадт", 4, 118, 17, 5, 0.12, 75, "barbara"),
    ("Сян Лін", "Pyro", "Polearm", "Лі Юе", 4, 108, 25, 4, 0.07, 96, "xiangling"),
    ("Ке Цін", "Electro", "Sword", "Лі Юе", 5, 120, 27, 5, 0.10, 105, "keqing"),
    ("Ци Ци", "Cryo", "Sword", "Лі Юе", 5, 130, 20, 7, 0.14, 70, "qiqi"),
    ("Ноель", "Geo", "Claymore", "Мондштадт", 4, 135, 21, 9, 0.16, 72, "noelle"),
    ("Ділюк", "Pyro", "Claymore", "Мондштадт", 5, 128, 29, 6, 0.10, 88, "diluc"),
    ("Джин", "Anemo", "Sword", "Мондштадт", 5, 132, 24, 7, 0.13, 86, "jean"),
    ("Венті", "Anemo", "Bow", "Мондштадт", 5, 108, 27, 4, 0.08, 110, "venti"),
    ("Чжун Лі", "Geo", "Polearm", "Лі Юе", 5, 145, 25, 10, 0.18, 82, "zhongli"),
    ("Райден", "Electro", "Polearm", "Інадзума", 5, 126, 30, 6, 0.11, 98, "raiden"),
    ("Кадзуха", "Anemo", "Sword", "Інадзума", 5, 116, 26, 5, 0.10, 108, "kazuha"),
    ("Ху Тао", "Pyro", "Polearm", "Лі Юе", 5, 112, 32, 4, 0.08, 102, "hutao"),
    ("Фуріна", "Hydro", "Sword", "Фонтейн", 5, 118, 28, 5, 0.11, 100, "furina"),
]


def create_game():
    characters = []
    for name, element, weapon, region, rarity, hp, damage, armor, resist, speed, slug in CHARACTER_ROSTER:
        characters.append(Character(
            name, hp, damage, armor, resist, speed,
            character_id=f"genshin:{slug}",
            image_path=f"assets/portraits/{slug}.png",
            details=f"{'★' * rarity}  ·  {element}  ·  {weapon}  ·  {region}",
            source="Genshin Impact — локальний каталог"
        ))
    return Game(characters)


class GameWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("RPG Legend")
        self.root.geometry("1120x760")
        self.root.minsize(900, 620)
        self.root.configure(bg=BG)
        os.makedirs(DATA_DIR, exist_ok=True)
        os.makedirs(CACHE_DIR, exist_ok=True)
        self.game = self._load_last_game()
        self.selected_ids = set()
        self.images = []
        self._build_interface()
        self.refresh()

    def _load_last_game(self):
        if os.path.exists(DEFAULT_SAVE):
            try:
                saved_game = Game.load(DEFAULT_SAVE)
                known_ids = {item.character_id for item in saved_game.characters}
                for character in create_game().characters:
                    if character.character_id not in known_ids:
                        saved_game.add_character(character)
                return saved_game
            except (OSError, ValueError, TypeError, KeyError):
                pass
        return create_game()

    def _button(self, parent, text, command, primary=False):
        return tk.Button(
            parent, text=text, command=command,
            bg=GOLD if primary else "#303a49",
            fg="#171923" if primary else TEXT,
            activebackground="#edc77d" if primary else "#3b485b",
            activeforeground="#171923" if primary else TEXT,
            relief="flat", bd=0, padx=13, pady=9,
            font=("Segoe UI", 9, "bold" if primary else "normal"),
            cursor="hand2"
        )

    def _build_interface(self):
        outer = tk.Frame(self.root, bg=BG, padx=18, pady=16)
        outer.pack(fill="both", expand=True)

        header = tk.Frame(outer, bg=BG)
        header.pack(fill="x", pady=14)
        tk.Label(header, text="RPG", bg=BG, fg=GOLD,
                 font=("Segoe UI", 25, "bold")).pack(side="left")
        tk.Label(header, text=" LEGEND", bg=BG, fg=TEXT,
                 font=("Segoe UI", 25, "bold")).pack(side="left")
        tk.Label(header, text="КАТАЛОГ ПЕРСОНАЖІВ · ПОКРОКОВА БИТВА",
                 bg=BG, fg=MUTED, font=("Segoe UI", 9)).pack(side="right", anchor="s")

        content = tk.Frame(outer, bg=BG)
        content.pack(fill="both", expand=True)

        catalog = tk.Frame(content, bg=PANEL, width=410,
                           highlightthickness=1, highlightbackground="#303947")
        catalog.pack(side="left", fill="both", padx=(0, 12))
        catalog.pack_propagate(False)
        tk.Label(catalog, text="КАТАЛОГ ПЕРСОНАЖІВ", bg=PANEL, fg=GOLD,
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=14, pady=14)

        catalog_actions = tk.Frame(catalog, bg=PANEL, padx=12)
        catalog_actions.pack(side="bottom", fill="x", pady=10)
        tk.Label(catalog_actions, text="ЛОКАЛЬНИЙ КАТАЛОГ · ПРАЦЮЄ БЕЗ ІНТЕРНЕТУ",
                 bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(fill="x", pady=(0, 7))
        self._button(catalog_actions, "+ Створити власного персонажа", self.add_character, True).pack(fill="x")

        self.cards_canvas = tk.Canvas(catalog, bg=PANEL, highlightthickness=0)
        scrollbar = ttk.Scrollbar(catalog, orient="vertical", command=self.cards_canvas.yview)
        self.cards_frame = tk.Frame(self.cards_canvas, bg=PANEL)
        self.cards_frame.bind(
            "<Configure>",
            lambda event: self.cards_canvas.configure(scrollregion=self.cards_canvas.bbox("all"))
        )
        self.cards_canvas.create_window((0, 0), window=self.cards_frame, anchor="nw", width=375)
        self.cards_canvas.configure(yscrollcommand=scrollbar.set)
        self.cards_canvas.pack(side="left", fill="both", expand=True, padx=(10, 0))
        scrollbar.pack(side="right", fill="y", padx=(0, 8))
        self.cards_canvas.bind_all("<MouseWheel>", self._scroll_cards)

        right = tk.Frame(content, bg=PANEL,
                         highlightthickness=1, highlightbackground="#303947")
        right.pack(side="left", fill="both", expand=True)

        toolbar = tk.Frame(right, bg=PANEL)
        toolbar.pack(fill="x", padx=14, pady=14)
        tk.Label(toolbar, text="ІГРОВИЙ ЖУРНАЛ", bg=PANEL, fg=GOLD,
                 font=("Segoe UI", 11, "bold")).pack(side="left")
        self.battle_status = tk.Label(toolbar, text="Бій не активний",
                                      bg=PANEL, fg=MUTED, font=("Segoe UI", 9))
        self.battle_status.pack(side="right")

        log_wrap = tk.Frame(right, bg="#141a23")
        log_wrap.pack(fill="both", expand=True, padx=12, pady=(0, 12))
        self.log = tk.Text(
            log_wrap, state="disabled", wrap="word",
            bg="#141a23", fg=TEXT, insertbackground=TEXT,
            font=("Consolas", 10), padx=14, pady=14,
            relief="flat", borderwidth=0
        )
        log_scroll = ttk.Scrollbar(log_wrap, command=self.log.yview)
        self.log.configure(yscrollcommand=log_scroll.set)
        self.log.pack(side="left", fill="both", expand=True)
        log_scroll.pack(side="right", fill="y")

        actions = tk.Frame(outer, bg=BG)
        actions.pack(fill="x", pady=(13, 0))
        self._button(actions, "Почати бій", self.start_battle, True).pack(side="left")
        self._button(actions, "Наступний хід", self.next_step).pack(side="left", padx=7)
        self._button(actions, "Відновити здоров’я", self.restore_party).pack(side="left")
        self._button(actions, "Зберегти", self.save_game).pack(side="right")
        self._button(actions, "Завантажити", self.load_game).pack(side="right", padx=7)
        self._button(actions, "Нова гра", self.start_new_game).pack(side="right")

        self.status = tk.Label(outer, text="", bg=BG, fg=MUTED,
                               font=("Segoe UI", 9), anchor="w")
        self.status.pack(fill="x", pady=(10, 0))

    def _scroll_cards(self, event):
        self.cards_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def refresh(self):
        for widget in self.cards_frame.winfo_children():
            widget.destroy()
        self.images.clear()
        for character in self.game.characters:
            self._create_character_card(character)
        self._write_log(self.game.history[-150:])
        self.status.configure(
            text=f"Персонажів: {len(self.game.characters)}   ·   Ходів: {self.game.turn_number}   ·   "
                 f"Обрано для бою: {len(self.selected_ids)}"
        )
        self.battle_status.configure(
            text="Бій триває" if self.game.battle_active else
                 (f"Переможець: {self.game.winner}" if self.game.winner else "Бій не активний")
        )

    def _create_character_card(self, character):
        card = tk.Frame(self.cards_frame, bg=CARD, padx=9, pady=9,
                        highlightthickness=1, highlightbackground="#354153")
        card.pack(fill="x", padx=3, pady=5)
        row = tk.Frame(card, bg=CARD)
        row.pack(fill="x")
        portrait = tk.Label(row, text="RPG", width=8, height=5,
                            bg="#171e29", fg=GOLD, font=("Segoe UI", 10, "bold"))
        image_path = character.image_path
        if image_path and not os.path.isabs(image_path):
            image_path = os.path.join(RESOURCE_DIR, image_path)
        if image_path and os.path.exists(image_path):
            try:
                from PIL import Image, ImageTk
                image = Image.open(image_path)
                image.thumbnail((72, 82))
                photo = ImageTk.PhotoImage(image)
                self.images.append(photo)
                portrait.configure(image=photo, text="", width=72, height=82)
            except (OSError, ImportError):
                pass
        portrait.pack(side="left", padx=(0, 10))
        info = tk.Frame(row, bg=CARD)
        info.pack(side="left", fill="both", expand=True)
        tk.Label(info, text=character.name, bg=CARD, fg=TEXT,
                 font=("Segoe UI", 10, "bold"), anchor="w").pack(fill="x")
        tk.Label(info, text=character.details or character.source,
                 bg=CARD, fg=MUTED, font=("Segoe UI", 8),
                 anchor="w", wraplength=235, justify="left").pack(fill="x", pady=(3, 4))
        state = "У бою" if character.is_alive else "Вибув"
        tk.Label(info, text=f"HP {character.health}/{character.max_health}  ·  "
                 f"ATK {character.damage}  ·  DEF {character.armor}  ·  {state}",
                 bg=CARD, fg=GREEN if character.is_alive else "#d97979",
                 font=("Segoe UI", 8), anchor="w").pack(fill="x")
        variable = tk.BooleanVar(value=character.character_id in self.selected_ids)
        def toggle(item=character, var=variable):
            if var.get():
                self.selected_ids.add(item.character_id)
            else:
                self.selected_ids.discard(item.character_id)
            self.status.configure(text=f"Обрано для бою: {len(self.selected_ids)}")
        tk.Checkbutton(
            card, text="Учасник бою", variable=variable, command=toggle,
            bg=CARD, fg=MUTED, activebackground=CARD, activeforeground=TEXT,
            selectcolor="#171e29", font=("Segoe UI", 8)
        ).pack(anchor="e", pady=(5, 0))

    def _write_log(self, lines):
        self.log.configure(state="normal")
        self.log.delete("1.0", "end")
        self.log.insert("end", "\n\n".join(lines) if lines else
                        "Каталог готовий. Оберіть персонажів і розпочніть бій.")
        self.log.configure(state="disabled")
        self.log.see("end")

    def add_character(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Створити персонажа")
        dialog.configure(bg=PANEL)
        dialog.transient(self.root)
        dialog.grab_set()
        fields = [
            ("Ім’я", "name", "Новий персонаж"),
            ("Здоров’я", "health", "100"),
            ("Шкода", "damage", "20"),
            ("Броня", "armor", "4"),
            ("Опір (0–1)", "resist", "0.1"),
            ("Швидкість", "speed", "80"),
        ]
        entries = {}
        frame = tk.Frame(dialog, bg=PANEL, padx=20, pady=18)
        frame.pack()
        for index, (label, key, default) in enumerate(fields):
            tk.Label(frame, text=label, bg=PANEL, fg=TEXT).grid(
                row=index, column=0, sticky="w", pady=5, padx=(0, 12))
            entry = tk.Entry(frame, bg="#141a23", fg=TEXT, insertbackground=TEXT,
                             relief="flat", width=25)
            entry.insert(0, default)
            entry.grid(row=index, column=1, pady=5, ipady=5)
            entries[key] = entry

        def submit():
            try:
                character = Character(
                    entries["name"].get(), int(entries["health"].get()),
                    int(entries["damage"].get()), int(entries["armor"].get()),
                    float(entries["resist"].get()), int(entries["speed"].get()),
                    character_id=f"user:{len(self.game.characters)}"
                )
                if not self.game.add_character(character):
                    raise ValueError("Персонаж із таким ім’ям або ідентифікатором уже існує.")
                dialog.destroy()
                self.refresh()
            except ValueError as error:
                messagebox.showerror("Помилка", str(error), parent=dialog)

        self._button(frame, "Створити", submit, True).grid(
            row=len(fields), column=0, columnspan=2, sticky="ew", pady=(12, 0))

    def start_battle(self):
        try:
            participant_ids = list(self.selected_ids) if self.selected_ids else None
            self.game.start_battle(participant_ids)
            self.refresh()
        except ValueError as error:
            messagebox.showwarning("Битва", str(error))

    def next_step(self):
        try:
            self.game.next_step()
            self.refresh()
            if not self.game.battle_active and self.game.winner:
                messagebox.showinfo("Битву завершено", f"Переможець: {self.game.winner}")
        except ValueError as error:
            messagebox.showinfo("Битва", str(error))

    def restore_party(self):
        if self.game.battle_active:
            messagebox.showwarning("Битва", "Під час бою не можна відновити здоров’я.")
            return
        self.game.restore_party()
        self.refresh()

    def save_game(self):
        filename = filedialog.asksaveasfilename(
            title="Зберегти гру", defaultextension=".json",
            initialfile="rpg_legend_save.json",
            filetypes=[("Збереження RPG Legend", "*.json")]
        )
        if filename:
            try:
                self.game.save(filename)
                self.game.save(DEFAULT_SAVE)
                self.status.configure(text=f"Збережено: {os.path.basename(filename)}")
            except OSError as error:
                messagebox.showerror("Помилка", str(error))

    def load_game(self):
        filename = filedialog.askopenfilename(
            title="Завантажити гру", filetypes=[("Збереження RPG Legend", "*.json")]
        )
        if not filename:
            return
        try:
            self.game = Game.load(filename)
            self.selected_ids.clear()
            self.refresh()
        except (OSError, ValueError, TypeError, KeyError) as error:
            messagebox.showerror("Помилка завантаження", str(error))

    def start_new_game(self):
        if messagebox.askyesno("Нова гра", "Створити нову гру? Поточний прогрес буде замінено."):
            self.game = create_game()
            self.selected_ids.clear()
            self.refresh()


def main():
    root = tk.Tk()
    GameWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()
