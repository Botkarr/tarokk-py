from basics import *
from players import Player, card_permute
import random


class Bot(Player):
    def __init__(self):
        super().__init__()
        self.pagatra_megy = False

    def subreset(self):
        self.pagatra_megy = False

    def licit(self, highest):
        ertek = self.evaluate_hand()

        # Egyszerű szabály: erősebb kéz -> alacsonyabb szám (pl. 0: szóló)
        if ertek > 10 and highest > 3:
            pass
        elif ertek > 15 and highest > 2:
            pass
        elif ertek > 24 and highest > 1:
            pass
        elif ertek > 29 and highest > 0:
            pass
        else:
            print(self.name + ": p")
            return "p"
        bid = highest - 1
        print(self.name + ": " + str(bid))
        return bid

    def skartol(self):
        self.hand = card_permute(self.hand)
        skart = []

        # Súlyozott sorrend (rosszabb lapokat előre)
        def skart_ertek(card):
            if card in HONOR:
                return 5  # ezeket ne dobja
            elif card in TAROKK:
                return 10
            return PONT.get(card[-1], 0)  # pl. A=1, K=5 → kisebb értékek jönnek előre

        self.hand.sort(key=skart_ertek)

        while len(self.hand) > 9:
            skart.append(self.hand.pop(0))  # legrosszabb lapot dobjuk

        return skart

    def call_help(self):
        for lap in TAROKK:
            if lap not in HONOR:
                if lap not in self.hand:
                    print(self.name + ": Segít a " + lap)
                    return lap
        print("ERROR. Nincs segítségül hívható lap")
        print(self.name + ": Segít a XX-as")
        return "XX"

    def bemond(self, bemondva_, allas):
        uj_bemondas = []

        tarokk_db = sum(1 for c in self.hand if c in TAROKK)
        skiz = "Skíz" in self.hand
        xxi = "XXI" in self.hand
        pagat = "I" in self.hand
        kiraly_db = sum(1 for c in self.hand if c[-1] == "K" and len(c) == 2)
        j, t, kkkk, d, p, xx1, v = allas[self.side]

        if (skiz and xxi) or (skiz and tarokk_db > 4 + t):
            uj_bemondas.append("t")
        if pagat and tarokk_db >= 7 + p:
            uj_bemondas.append("i")
            uj_bemondas.append(str(tarokk_db))
            print("Pagátra megy")
            self.pagatra_megy = True
        if tarokk_db > 5 + kkkk and any((skiz, xxi)):
            uj_bemondas.append("4k")
        if tarokk_db > 6 + d:
            uj_bemondas.append("d")
        if skiz and tarokk_db > 6 + xx1:
            uj_bemondas.append("xxi")
        if skiz and xxi and tarokk_db > 5 + v:
            uj_bemondas.append("v")

        # Tarokkszám random, ha elég van
        if tarokk_db >= 5 and random.random() < 0.5:
            uj_bemondas.append(str(tarokk_db))

        # kontra figyelés másokra (marad)
        # Valaki más bemondásait nézzük-e kontra céljából
        # már nem látom teljesen át
        for player, bemondas_lista in bemondva_.items():
            if player == self:
                continue
            if not bemondas_lista:
                continue

            utolso_bemondas = bemondas_lista[-1]
            if isinstance(utolso_bemondas, list):
                for b in utolso_bemondas:
                    if b in BEMONDASOK and random.random() < 0.25:
                        # 30% eséllyel kontráz
                        uj_bemondas.append("x" + b)

        return self.check_bemondas_legality(uj_bemondas if uj_bemondas else ["p"], bemondva_, allas)

    def play_a_card(self, on_table, recent_order):
        legal = [lap for lap in self.hand if self.check_is_legal(on_table, lap)]
        legal = card_permute(legal)

        # Te kezdesz
        if not on_table:
            # ha sok tarokkod van, kezdj tarokkal
            tarokkok = [lap for lap in legal if lap in TAROKK]
            if tarokkok and random.random() < 0.5:
                return tarokkok[0] if tarokkok[0] != "I" or len(tarokkok) == 1 else tarokkok[1]
            # különben kezdj kis színessel
            szines = [lap for lap in legal if lap not in TAROKK]
            if szines:
                szines.sort(key=lambda c: PONT.get(c[-1], 0))
                return szines[0]
            return legal[0]

        # Elemzés: ki vezet most az asztalon
        vezeto_lap, jelenlegi_vezeto = who_won(on_table, recent_order)
        partner = self.side == jelenlegi_vezeto.side

        # Ha a partnered vezet → ne üss rá
        if partner:
            return legal[-1]

        # Ha a partnered vezet → ne üss rá
        else:
            if vezeto_lap in TAROKK and legal[0] in TAROKK:
                if TAROKK.index(legal[0]) < TAROKK.index(vezeto_lap):
                    return legal[0]
                else:
                    return legal[0] if legal[0] != "I" or len(legal) == 1 else legal[1]
            elif legal[0] in TAROKK:
                return legal[0] if legal[0] != "I" or len(legal) == 1 else legal[1]
            else:
                return legal[0]
