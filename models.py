from dataclasses import dataclass, asdict


@dataclass
class Character:
    name: str
    health: int
    damage: int
    armor: int
    resist: float
    speed: int
    max_health: int | None = None
    character_id: str | None = None
    image_path: str | None = None
    details: str = ""
    source: str = "user"

    def __post_init__(self):
        self.name = self.name.strip()
        if not self.name:
            raise ValueError("Ім'я персонажа не може бути порожнім.")
        if min(self.health, self.damage, self.armor, self.speed) < 0:
            raise ValueError("Характеристики не можуть бути від'ємними.")
            raise ValueError("Здоров'я має бути більшим за нуль.")
        if not 0 <= self.resist <= 1:
            raise ValueError("Опір має бути в діапазоні від 0 до 1.")
        if self.max_health is None:
            self.max_health = self.health
        if self.max_health <= 0 or self.health < 0 or self.health > self.max_health:
            raise ValueError("Максимальне здоров'я задано некоректно.")

    @property
    def is_alive(self):
        return self.health > 0

    def take_damage(self, amount):
        self.health = max(0, self.health - max(0, int(amount)))

    def restore(self):
        self.health = self.max_health

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data):
        return cls(**data)
