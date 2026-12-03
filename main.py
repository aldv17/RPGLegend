import os
import argparse

from game import Game
from gui import main as run_gui, create_game


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SAVE_FILE = os.path.join(BASE_DIR, "data", "last_save.json")



def run_console():
    game = Game.load(SAVE_FILE) if os.path.exists(SAVE_FILE) else create_game()
    while True:
        print("\\n=== RPG Legend ===")
        print("1. Розпочати бій")
        print("2. Наступний хід")
        print("3. Додати персонажа")
        print("4. Показати каталог")
        print("5. Зберегти гру")
        print("6. Завантажити гру")
        print("7. Історія")
        print("0. Зберегти та вийти")
        choice = input("Вибір: ").strip()
        try:
            if choice == "1":
                game.start_battle()
            elif choice == "2":
                print(game.next_step())
            elif choice == "3":
                name = input("Ім’я: ").strip()
                values = [
                    int(input("Здоров’я: ")), int(input("Шкода: ")),
                    int(input("Броня: ")), float(input("Опір (0–1): ")),
                    int(input("Швидкість: "))
                ]
                game.add_character(Character(name, *values))
            elif choice == "4":
                for item in game.characters:
                    print(f"{item.name}: HP {item.health}/{item.max_health}, "
                          f"ATK {item.damage}, DEF {item.armor}, "
                          f"RES {item.resist:.0%}, SPD {item.speed}")
            elif choice == "5":
                game.save(SAVE_FILE)
                print("Гру збережено.")
            elif choice == "6":
                game = Game.load(SAVE_FILE)
                print("Гру завантажено.")
            elif choice == "7":
                print("\\n".join(game.history) or "Історія порожня.")
            elif choice == "0":
                game.save(SAVE_FILE)
                break
            else:
                print("Невідомий пункт меню.")
        except (ValueError, OSError, KeyError) as error:
            print(f"Операцію не виконано: {error}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="RPG Legend")
    parser.add_argument("--console", action="store_true", help="запустити текстовий режим")
    args = parser.parse_args()
    if args.console:
        run_console()
    else:
        run_gui()
