from dataclasses import dataclass

@dataclass
class Rotta:
    id: int
    id_magazzino1: int
    id_magazzino2: int
    distanza : float
    tipo_strada: str
    durata: str
    anno: int

    def __eq__(self, other):
        pass

    def __str__(self):
        pass

    def __repr__(self):
        pass