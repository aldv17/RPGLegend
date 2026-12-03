import json
import os

from combat import Combat
from models import Character


class Game:
    SAVE_VERSION = 1

    def __init__(self, characters=None):
        self.characters = characters or []
        self.history = []
        self.turn_number = 0
        self.battle_order = []
        self.battle_members = []
        self.battle_active = False
        self.winner = None

    def living_characters(self):
        return [item for item in self.characters if item.is_alive]

    def get_character(self, character_id):
        for character in self.characters:
            if character.character_id == character_id:
                return character
        return None

    def add_character(self, character):
        if any(item.character_id and item.character_id == character.character_id
               for item in self.characters):
            return False
        if any(item.name.casefold() == character.name.casefold()
               for item in self.characters):
            return False
        self.characters.append(character)
        self.history.append(f"До каталогу додано персонажа «{character.name}».")
        return True

    def start_battle(self, participant_ids=None):
        if self.battle_active:
            raise ValueError("Поточний бій ще не завершено.")
        if participant_ids:
            selected = [self.get_character(item) for item in participant_ids]
            participants = [item for item in selected if item and item.is_alive]
        else:
            participants = self.living_characters()
        if len(participants) < 2:
            raise ValueError("Для бою потрібно щонайменше два живих персонажі.")
        self._normalize_local_ids()
        self.battle_members = [item.character_id for item in participants]
        self.battle_order = [
            item.character_id for item in sorted(participants, key=lambda item: item.speed, reverse=True)
        ]
        self.battle_active = True
        self.winner = None
        self.history.append("Бій розпочато. Порядок ходів визначено за швидкістю.")

    def _normalize_local_ids(self):
        for index, character in enumerate(self.characters):
            if not character.character_id:
                character.character_id = f"local:{index}"

    def next_step(self):
        if not self.battle_active:
            raise ValueError("Спочатку потрібно розпочати бій.")
        living = {item.character_id: item for item in self.living_characters()
                  if item.character_id in self.battle_members}
        if len(living) <= 1:
            return self._finish_battle(living)
        while self.battle_order:
            attacker_id = self.battle_order.pop(0)
            attacker = living.get(attacker_id)
            if attacker is None:
                continue
            targets = [item for key, item in living.items() if key != attacker_id]
            if not targets:
                break
            defender = min(targets, key=lambda item: (item.health, item.name))
            damage = Combat.attack(attacker, defender)
            self.turn_number += 1
            line = (
                f"Хід {self.turn_number}: {attacker.name} атакує {defender.name}. "
                f"Завдано {damage} шкоди. "
                f"Здоров’я цілі: {defender.health}/{defender.max_health}."
            )
            self.history.append(line)
            if not defender.is_alive:
                self.history.append(f"Персонаж «{defender.name}» вибув із бою.")
            remaining = {item.character_id: item for item in self.living_characters()
                         if item.character_id in self.battle_members}
            if len(remaining) <= 1:
                return self._finish_battle(remaining)
            if not self.battle_order:
                self.battle_order = [
                    item.character_id for item in sorted(
                        (item for item in self.living_characters()
                         if item.character_id in self.battle_members),
                        key=lambda item: item.speed, reverse=True
                    )
                ]
                self.history.append("Розпочато наступний раунд.")
            return line
        remaining = {item.character_id: item for item in self.living_characters()
                     if item.character_id in self.battle_members}
        return self._finish_battle(remaining)

    def _finish_battle(self, living):
        self.battle_active = False
        self.battle_order = []
        self.battle_members = []
        if len(living) == 1:
            self.winner = next(iter(living.values())).name
            line = f"Переможець: {self.winner}."
        else:
            line = "Бій завершено без переможця."
        self.history.append(line)
        return line

    def restore_party(self):
        for character in self.characters:
            character.restore()
        self.history.append("Здоров’я всіх персонажів відновлено.")

    def save(self, filename):
        data = {
            "version": self.SAVE_VERSION,
            "characters": [item.to_dict() for item in self.characters],
            "history": self.history,
            "turn_number": self.turn_number,
            "battle_order": self.battle_order,
            "battle_members": self.battle_members,
            "battle_active": self.battle_active,
            "winner": self.winner,
        }
        folder = os.path.dirname(os.path.abspath(filename))
        os.makedirs(folder, exist_ok=True)
        temporary = filename + ".tmp"
        with open(temporary, "w", encoding="utf-8") as stream:
            json.dump(data, stream, ensure_ascii=False, indent=2)
        os.replace(temporary, filename)

    @classmethod
    def load(cls, filename):
        with open(filename, "r", encoding="utf-8") as stream:
            data = json.load(stream)
        if not isinstance(data, dict) or "characters" not in data:
            raise ValueError("Файл не містить коректного збереження RPG Legend.")
        game = cls([Character.from_dict(item) for item in data["characters"]])
        game.history = data.get("history", [])
        game.turn_number = data.get("turn_number", 0)
        game.battle_order = data.get("battle_order", [])
        game.battle_members = data.get("battle_members", game.battle_order.copy())
        game.battle_active = data.get("battle_active", False)
        game.winner = data.get("winner")
        return game
