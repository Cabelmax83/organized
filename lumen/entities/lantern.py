"""Lanterne du héros : état de prise en main.

La lumière, l'huile et le rendu de la lanterne viendront plus tard ; pour
l'instant seul l'état « prise en main / rangée » existe et pilote
l'animation `lantern_taking` du joueur.
"""


class Lantern:
    def __init__(self) -> None:
        self.equipped = False

    def toggle(self) -> bool:
        """Prend la lanterne si elle est rangée, la range sinon."""
        self.equipped = not self.equipped
        return self.equipped
