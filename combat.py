class Combat:
    @staticmethod
    def calculate_damage(attacker, defender):
        after_armor = max(0, attacker.damage - defender.armor)
        after_resistance = after_armor * (1 - defender.resist)
        return max(0, round(after_resistance))

    @staticmethod
    def attack(attacker, defender):
        damage = Combat.calculate_damage(attacker, defender)
        defender.take_damage(damage)
        return damage
