from basics import *
import re


def hidden_input(text):
    """input kisegítő"""
    return input("\t" * 10 + text)


def card_permute(cards):
    """Lapok sorba rendezése, az alapján, hogy milyen sorrendben szerepelnek az alap pakliban"""
    permuted = []
    for lap in LAPOK:
        if lap in cards:
            permuted.append(lap)
    return permuted


class Player:
    """Player osztály, minden játéklos (gép is ember is)"""
    def __init__(self):
        self.side = False               # azaz a felvevővel van?
        self.hand = []
        self.claimed = []
        self.name = "rnd player"
        self.can_bid = False
        self.tarokk_bemondva = False
        self.osszpont = 0
        self.player = False

    def reset(self):
        self.side = False  # azaz a felvevővel van?
        self.hand = []
        self.claimed = []
        self.can_bid = False
        self.tarokk_bemondva = False
        self.subreset()

    def subreset(self):
        #  felülírva a gyerekosztályban
        pass

    def evaluate_hand(self):
        """A kéz értékelése, a botokonak fontos"""
        ertek = 0
        kiraly_db = sum(1 for c in self.hand if len(c) == 2 and c[-1] == "K")
        ertek += kiraly_db

        # Honőrök
        skiz = "Skíz" in self.hand
        xxi = "XXI" in self.hand
        pagat = "I" in self.hand
        ertek += 7 * skiz + 6 * xxi + 3 * pagat

        # Nem-honőr tarokkok
        for c in self.hand:
            if c in TAROKK and c not in HONOR:
                tarokk_ertek = TAROKK_TO_INT[c]  # 2–20 között
                # Skálázás 2–20 → 1–4 tartományba (lineáris)
                suly = 1.2 + 3 * (tarokk_ertek - 2) / 18
                ertek += suly

        return int(ertek)

    def set_can_bid(self, visit=False):
        """Ellenőrzi licitálhat e az adott játékos"""
        lapok_ = card_permute(self.hand)
        if visit:
            print_cards(lapok_.copy(), end_="  -  ")
            print(self.evaluate_hand(), end="  -  ")
        if "XXI" in lapok_ or "Skíz" in lapok_ or "I" in lapok_:
            self.can_bid = True
            if visit:
                print("licitálhatsz.")
        else:
            self.can_bid = False
            if visit:
                print("nem licitálhatsz.")

    def check_bemondas_legality(self, most_bemondva_, bemondasok_, allas):
        """Ellenőrzi a megtörtént bemondásokat, csak azt engedi tovább, ami szabályos volt"""
        censored = []

        # tarokk segítségül hívása
        if all(szo == [] for szo in bemondasok_):
            for text in most_bemondva_:
                if (text in TAROKK) and (text not in HONOR) and (censored == []):
                    censored.append(text)
                    break

        # tarokkszám
        for text in most_bemondva_:
            if text in ("1", "2", "3", "4", "5", "6", "7", "8", "9"):
                tarokk_db = 0
                for lap in self.hand:
                    if lap in TAROKK:
                        tarokk_db += 1
                if self.tarokk_bemondva:
                    break
                else:
                    censored.append(str(tarokk_db))
                    self.tarokk_bemondva = True
                break

        # bemondás, kontra
        # TODO: szükséges lapok meglétének ellenőrzése
        for text in most_bemondva_:
            # Reguláris kifejezéssel ellenőrizzük az elején levő 'x'-eket és a szót
            match = re.fullmatch(r"(x{0,7})(\w+)", text)

            if match:
                x_ek = len(match.group(1))
                szo = match.group(2)
                # print(f"x_resz: -{self.name}-{szo}-{x_ek}- vége")

                if szo in BEMONDASOK:
                    ind = BEMONDASOK.index(szo)
                    if x_ek % 2 == 0 and allas[self.side][ind] % 2 == 0:
                        if ind != 0 or allas[self.side][ind] != 0:
                            allas[self.side][ind] += 1
                            censored.append("x" * (allas[self.side][ind] - 1) + szo)
                    elif x_ek % 2 == 1 and allas[not self.side][ind] % 2 == 1:
                        allas[not self.side][ind] += 1
                        censored.append("x" * (allas[not self.side][ind] - 1) + szo)

        # passz
        censored.append("p")

        print(self.name, end=": ")
        for szo in censored:
            print(szo + " ", end="")
        print()
        return censored

    def check_is_legal(self, on_table, card, is_important=False):
        """Megnézi szabályos volt e az adott kártya letétele"""
        if card in self.hand:
            # ha ő kezd:
            if not on_table:
                return card

            # ha tarokkkal kezdődött:
            elif on_table[0] in TAROKK:
                if card in TAROKK:
                    return card
                elif not any(card_ in TAROKK for card_ in self.hand):
                    # vagyis ha nincs tarokk a kézben:
                    return card
                else:
                    if is_important:
                        print(f"Hoppá! Van tarokk a kézben {self.name} de nem azt rakott, hanem ezt: {card}")
                    return False

            # ha színessel kezdődött
            else:
                color = on_table[0][0]
                # ha színt rakott
                if card[0] == color:
                    return card
                # ha nincs szín a kézben:
                elif not any(card_[0] == color for card_ in self.hand):
                    if card in TAROKK:
                        return card
                    elif not any(card_ in TAROKK for card_ in self.hand):
                        # = nincs tarokkja
                        return card
                    else:
                        if is_important:
                            print(f"Hoppá! Van tarokk a kézben {self.name} de nem azt rakott, hanem ezt: {card}")
                        return False
                # ha van szín, de nem azt rakott
                else:
                    if is_important:
                        print(f"Hoppá! van {color} a kézben {self.name} de nem azt rakott, hanem ezt: {card}")
                    return False

        else:
            if is_important:
                print(f"log: no card in hand. name:{self.name}, card:{card}")
            return False


class User(Player):
    """Ő már peciálisn egy ember játékos"""
    def __init__(self):
        super().__init__()
        self.player = True

    def licit(self, highest):
        """Licit bekérése"""
        bid = False
        while not bid:
            try:
                bid = input(self.name + ": ")
                if bid != "p":
                    bid = int(bid)
                    # TODO: "Tartom" kidolgozása
                    if bid >= highest:
                        print("Érvénytelen licit, magasabb érték már vállalva van")
                        bid = False
                    bid = str(bid)
                else:
                    return "p"
            except ValueError:
                print("Helytelen formula, kérlek egy 0-3 számmal licitálj!"
                      "\n(3-hármasjáték, 2-kettesjáték...0-szólójáték)")
                bid = False
        return int(bid)

    def skartol(self):
        """skart bekérése"""
        self.hand = card_permute(self.hand)
        print(f'Skartolj {len(self.hand)-9} lapot! Kártyáid:')
        print_cards(self.hand.copy(), in_one_line=5)
        skartba = input("Skartolom: ")
        skartba = skartba.replace(" ", "")
        skartba = skartba.strip().split(",")

        skartba_uj = []
        for i in skartba:
            try:
                skartba_uj.append(int(i)-1)
            except ValueError:
                print(f"Hoppá! A {i} nem egy szám! A skartolni kívánt lap sorszámát add meg!")
        skartba_uj.sort(reverse=True)

        skart = []
        for szam in skartba_uj:
            try:
                skart.append(self.hand[szam])
                del self.hand[szam]
            except IndexError:
                print(f"Nincs is {szam+1}. lap!")

        if len(self.hand) > 9:
            return skart + self.skartol()
        else:
            return skart

    def call_help(self):
        """segítségül hívás (csak felvevőként) azaz első bemondás"""
        proba = 0
        while proba < 4:
            lap = input(self.name + ": Segít a ")
            if lap in TAROKK and lap not in HONOR:
                return lap
            print("érvénytelen")
        print("ERROR. Nincs több próbálkozás")
        print(self.name + ": Segít a XX-as")
        return "XX"

    def bemond(self, bemondva_, allas):
        """Bemondások"""
        text = hidden_input(self.name + ": ")
        text = text.strip().split(" ")
        hiba = False
        for word in text:
            if word.strip("x") not in BEMONDASOK + ("p", "1", "2", "3", "4", "5", "6", "7", "8", "9") + TAROKK \
                    or word in HONOR:
                print("érvénytelen bemondás: " + word + "  \t próbáld újra!")
                hiba = True
        if hiba:
            return self.bemond(bemondva_, allas)
        else:
            return self.check_bemondas_legality(text, bemondva_, allas)

    def play_a_card(self, on_table, recent_order):
        """Kártya kijátszása, recent order azonos nevűség miatt kell"""
        # print("A lapjaid:")
        print_cards(self.hand.copy(), end_="")
        lap = None
        while not lap:
            ki = hidden_input(self.name + ": ")
            try:
                lap = self.hand[int(ki)-1]
            except ValueError:
                print("Rossz formátum! pls számot 1-max tartományban!")
                lap = None
            except IndexError:
                print("Túl nagy vagy túl kicsi szám")
                lap = None
            lap = self.check_is_legal(on_table, lap, True)
        return lap
