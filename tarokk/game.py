"""Licitálás:
    a következő számokat adhatod meg: 3, 2, 1, 0. ezek jelentése: 3 - hármasjáték,
    2-kettesjáték, ... 0 - szólójáték. A xx-es hívásos tarokk szabályai érvényesek, kivéve az ivitet, és a tartást
skartolás:
    a lapok ki vannak printelve (5 egy sorban, és a skartolni kívántak számát kell megadni, vesszővel és
    tetszés szerint szóközzel elválasztva. Ne a python-féle, hjanem az intuitív sorszám kerüljön megadásra!
    (azaz 1-el kezdődik..)
bemondások:
    A bemondani kívánt figurák jelét (:BEMONDASOK) írd, kontra esetén megfelelő számú x-szel. a tarokkszám egy szám 0-9
    tartományban, a hívás a hívott tarokk neve (:TAROKK). Az esetleges hibákat a kontra nagyságában, illetve a bemondott
    taropkkszámban, vagy annak elmaradását a játék javítja
Lejátszás:
    mind a skartolsánál, illetve addig kéri a számot a rendszer, amíg az nem megfelelő"""

import random
import time
import players
import bots
from basics import *

WAIT = 0    # várakozási idő

# az összes kártyalap állandó listája


def rendez_felvevore(emberek, felvevo):
    idx = emberek.index(felvevo)
    return emberek[idx:] + emberek[:idx]


def set_sides(elsoszo, players_, felvevo_):
    with_me = [felvevo_]
    opponent = []
    for player in players_:
        if player != felvevo_:
            if elsoszo in player.hand:
                with_me.append(player)
            else:
                opponent.append(player)

    for player in with_me:
        player.side = True
    return with_me, opponent


def play_a_turn(recent_order, last, log):
    on_table = []
    for player in recent_order:
        rakott = player.check_is_legal(on_table, player.play_a_card(on_table, recent_order))
        while not rakott:
            rakott = player.check_is_legal(on_table, player.play_a_card(on_table, recent_order))
        print(player.name + ": " + rakott)
        player.hand.remove(rakott)
        on_table.append(rakott)
    print()

    w_card, winner = who_won(on_table, recent_order)
    if last and w_card == "I":
        game_forms.pagatultimo = True
    elif w_card == "Skíz" and "XXI" in on_table:
        game_forms.xxi_fogas = True

    winner.claimed.append(on_table.copy())
    log.append(on_table.copy)
    order = rendez_felvevore(recent_order, winner)
    return order, log


class game_forms:
    # skartok
    skartok = {
        True: [],
        False: []
        }

    # pagátultimó
    pagatultimo = False
    pagatos = None

    # Huszonegy fogás
    xxi_fogas = False
    skizes = None
    xxis = None

    @classmethod
    def set_honors(cls, everyone_):
        for player in everyone_:
            if "I" in player.hand:
                cls.pagatos = player
            if "XXI" in player.hand:
                cls.xxis = player
            if "Skíz" in player.hand:
                cls.skizes = player

    # játék és duplajáték szimulálva a számolásban
    @staticmethod
    def tuletroa(alanyok):
        honorok = 0
        for player in alanyok:
            for claimed in player.claimed:
                for honor in HONOR:
                    if honor in claimed:
                        honorok += 1
        if honorok == 3:
            return True
        else:
            return False

    @staticmethod
    def negykiraly(alanyok):
        kiralyok = 0
        for player in alanyok:
            for claimed in player.claimed:
                for lap in claimed:
                    if lap[-1] == "K":
                        kiralyok += 1
        if kiralyok == 4:
            return True
        else:
            return False

    @staticmethod
    def volat(alanyok):
        utes = 0
        for alany in alanyok:
            for _ in alany.claimed:
                utes += 1
        if utes == 9:
            return True
        else:
            return False

    @classmethod
    def pontszam(cls, oldal):
        konto = 0
        side = oldal[0].side
        for player in oldal:
            for won in player.claimed:
                for lap in won:
                    if lap in HONOR:
                        konto += 5
                    elif lap in TAROKK:
                        konto += 1
                    else:
                        konto += PONT[lap[-1]]

        for lap in cls.skartok[side]:
            if lap in HONOR:
                konto += 5
            elif lap in TAROKK:
                konto += 1
            else:
                konto += PONT[lap[-1]]
        return konto

    @classmethod
    def reset(cls):
        cls.skartok = {True: [], False: []}
        cls.pagatultimo = False
        cls.pagatos = None
        cls.xxi_fogas = False
        cls.skizes = None


# ----------------------------------------------------------------------------------------------------------------------
# game mechanics
# ----------------------------------------------------------------------------------------------------------------------


def beginning(everyone_):
    """Az osztás, licitálás és skartolás. visszatér: pontérték, felvevő, ellenfél skartja, felvevő skartja"""
    # Osztás:
    pakli = list(LAPOK)
    random.shuffle(pakli)  # Megkeverjük a paklit

    for i, player in enumerate(everyone_):
        player.hand = [pakli.pop() for _ in range(9)]

    # Licitálás:
    for player in everyone_:
        time.sleep(WAIT)
        player.set_can_bid(player.player)

    print()
    highest = 4
    h_who = None
    passes = 0
    first_lap = True
    the_last_won = False
    while highest > 0 and passes < 3:
        time.sleep(WAIT)
        for player in everyone_:
            if player.can_bid:
                # licitál, ha tud
                bid = player.licit(highest)
                if bid == "p":
                    passes += 1
                    player.can_bid = False
                else:
                    highest = bid
                    h_who = player
            elif first_lap:
                passes += 1
                print(player.name + ": p")
            else:
                print(player.name + ": p")

            # ellenőrzi, nem kell e a 4. játékosnak megadni az esélyt, vagy nincs e vége a licitálásnak
            if highest == 0 or passes >= 3:
                # print(str(highest) + str(passes))
                if first_lap and highest == 4:
                    bid = everyone_[-1].licit(highest)
                    if bid != 'p':
                        highest, h_who = bid, everyone_[-1]
                        the_last_won = True
                break
        if the_last_won:
            break
        first_lap = False

    if highest == 4:
        print("A játékot senki nem vállalta. Kilépés")
        return False
    print(f'\njáték: {highest}\n'
          f'felvevő: {h_who.name}\n')

    # skartolás
    print("\nSKARTOLÁS:\n")
    ready = False
    skart_lista = rendez_felvevore(everyone_, h_who)
    elso = True                         # kell, mert a felvevő skartj külön van a többiekétől
    skart_ellen = []
    skart_felv = []
    for i, player in enumerate(skart_lista):
        talonbol = [pakli.pop() for _ in range(SKARTBOL[highest][i])]
        player.hand += talonbol
        if elso:
            game_forms.skartok[True] = player.skartol()
            elso = False
        else:
            game_forms.skartok[False] += player.skartol()

    game_forms.set_honors(everyone_)
    return 4-highest, h_who


def bemondasok(everyone_, felvevo_):
    print("\nBEMONDÁSOK:\n")
    bemondva = {everyone_[0]: [],
                everyone_[1]: [],
                everyone_[2]: [],
                everyone_[3]: []}
    allas = {True: [0] * 7,
             False: [0] * 7}
    allas[True][0] = 1
    everyone_ = rendez_felvevore(everyone_, felvevo_)
    time.sleep(WAIT*2.5)
    called = felvevo_.call_help()
    felvevok, ellenpar = set_sides(called, everyone_, felvevo_)

    i = 0
    passes_streak = 0
    while passes_streak < 3:
        time.sleep(WAIT)
        soron = everyone_[i]
        bemondas = soron.bemond(bemondva, allas)
        if bemondas == ["p"]:
            passes_streak += 1
        else:
            passes_streak = 0
        bemondva[soron].append(bemondas)
        '''
        print("állás:")
        print(allas)
        print("bemondva:")
        print(bemondva.values())
        '''

        i += 1
        if i == 4:
            i = 0
    return allas, felvevok, ellenpar


def game(everyone_, indulo_):
    log = []
    everyone_ = rendez_felvevore(everyone_, indulo_)
    print("\nLejátszás:\n")
    for i in range(9):
        everyone_, log = play_a_turn(everyone_, True if i == 8 else False, log)
    return log


def szamolas(felvevok, ellenpar, vallalas, pont):
    figures = {True: [0] * 7,
               False: [0] * 7}

    # figurák ( + játék később)
    for oldal in (felvevok, ellenpar):
        csendes_volat = False
        csendes_duplajatek = False
        side = oldal[0].side
        ponthely = figures[side]

        # volát
        vallalt = vallalas[side][6]
        if game_forms.volat(oldal):
            ponthely[6] += (2 ** vallalt) * pont * 3
            if vallalt == 0:
                csendes_volat = True
        else:
            ponthely[6] -= (2 ** vallalt) * pont * 3 if vallalt != 0 else 0

        # tulétroá
        vallalt = vallalas[side][1]
        if game_forms.tuletroa(oldal):
            if not csendes_volat:
                ponthely[1] += 2 ** vallalt
        else:
            ponthely[1] -= 2 ** vallalt if vallalt != 0 else 0

        # 4 király
        vallalt = vallalas[side][2]
        if game_forms.negykiraly(oldal):
            if not csendes_volat:
                ponthely[2] += 2 ** vallalt
        else:
            ponthely[2] -= 2 ** vallalt if vallalt != 0 else 0

        # duplajáték
        vallalt = vallalas[side][3]
        if game_forms.pontszam(oldal) >= 71:
            ponthely[3] += 2 * pont * 2 ** vallalt
            if vallalt == 0:
                csendes_duplajatek = side
        else:
            ponthely[3] -= pont * 2 * 2 ** vallalt if vallalt != 0 else 0

        # pagátultimó
        vallalt = vallalas[side][4]
        if game_forms.pagatultimo and game_forms.pagatos in oldal:
            ponthely[4] += 5 * (2 ** vallalt)
        else:
            ponthely[4] -= 5 * (2 ** vallalt) if vallalt != 0 else 0

        # XXi fogás
        vallalt = vallalas[side][5]
        if game_forms.xxi_fogas and game_forms.skizes in oldal:
            ponthely[5] += 21 * 2 ** vallalt
        else:
            ponthely[5] -= 21 * 2 ** vallalt if vallalt != 0 else 0

        # játék
        if side:
            vallalt = vallalas[side][0]
            j_pont = game_forms.pontszam(oldal)
            if j_pont >= 48:
                if not csendes_duplajatek:
                    ponthely[0] += pont * 2 ** (vallalt-1)
            else:
                ponthely[0] -= pont * 2 ** vallalt if vallalt != 0 else 0

    print()
    for oldal, nev in (felvevok, "Felvevők"), (ellenpar, "Ellenpár"):
        side = oldal[0].side
        print()
        print(nev + ": ")
        for player in oldal:
            print("\t" + player.name, end="")
        print()
        print(f"\tütött pontok: {game_forms.pontszam(oldal)}")
        print("\tMegnyert:")
        for i, pont in enumerate(figures[side]):
            if pont > 0:
                x = vallalas[side][i]
                print("\t\t" + ("x" * (x - 1) if x != 0 else "cs ") + BEMONDAS_NEV[BEMONDASOK[i]] + "\t\t" + str(pont))
        print("\tElvesztett:")
        for i, pont in enumerate(figures[side]):
            if pont < 0:
                print("\t\t" + "x" * (vallalas[side][i] - 1) + " " + BEMONDAS_NEV[BEMONDASOK[i]] + "\t\t" + str(pont))

    print()
    print("Vagyis a játékot nyerte: ", end="")
    felv_pont = sum(figures[True])
    ell_pont = sum(figures[False])
    pont_ossz = felv_pont - ell_pont
    if pont_ossz > 0:
        print(f"A felvevő(k), {pont_ossz} ponttal.")
    elif pont_ossz < 0:
        print(f"A ellen-oldal, {-pont_ossz} ponttal.")
    else:
        print("senki, mert döntetlen")
    print("Gratulálok")

    # a bemondásokért járó pontok.
    '''
    BEM_PONTOK = {"t": 2,  # pagáttal tilos, cs1, csendes voláttal nincs.
                  "4k": 2,  # csendes voláttal nincs nincs. cs1
                  "d": 8,  # illetve pontosabban a játék 2 ill 4 szerese,
                  # ellenfél is mondhatja, de csak kontra után, csendes d esetén a játék pontja nem számít
                  "p": 10,  # cs 5, bemondásakor muszáj bemondani a tarokkszámot is
                  "21": 42,  # cs21,
                  "v": 6}  # azaz a játék 6-szorosa (cs3*)'''
    return pont_ossz


# ----------------------------------------------------------------------------------------------------------------------
# Main
# ----------------------------------------------------------------------------------------------------------------------


def main():
    p1 = players.User()
    p1.name = "You"
    p2 = bots.Bot()
    p2.name = "bot1"
    p3 = bots.Bot()
    p3.name = "Bot2"
    p4 = bots.Bot()
    p4.name = "Bot3"

    i = 0
    while True:
        game_forms.reset()
        everyone = (p1, p2, p3, p4)
        for player in everyone:
            player.reset()
        vissza = beginning(everyone)
        if vissza:
            pont, felvevo = vissza
            vallalas, felvevok, ellenpar = bemondasok(everyone, felvevo)
            log = game(everyone, everyone[i])
            pontok = szamolas(felvevok, ellenpar, vallalas, pont)

            for player in felvevok:
                player.osszpont += pontok
            print()
            for player in everyone:
                print(player.name + ": " + str(player.osszpont))
            print()
        if i < 3:
            i += 1
        else:
            i = 0


if __name__ == "__main__":
    main()
