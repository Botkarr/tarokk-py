# a teljes pakli:
LAPOK = ("Skíz", "XXI", "XX", "XIX", "XVIII",
         "XVII", "XVI", "XV", "XIV", "XIII",
         "XII", "XI", "X", "IX", "VIII", "VII",
         "VI", "V", "IV", "III", "II", "I",
         "♦K", "♦D", "♦L", "♦B", "♦A",
         "♥K", "♥D", "♥L", "♥B", "♥A",
         "♣K", "♣D", "♣L", "♣B", "♣A",
         "♠K", "♠D", "♠L", "♠B", "♠A")
# ebből ún. tarokk lap:
TAROKK = ("Skíz", "XXI", "XX", "XIX", "XVIII",
          "XVII", "XVI", "XV", "XIV", "XIII",
          "XII", "XI", "X", "IX", "VIII", "VII",
          "VI", "V", "IV", "III", "II", "I")
# ebből ún. Honőr
HONOR = ("Skíz", "XXI", "I")
# színes lapok pontértéke
PONT = {"K": 5, "D": 4, "L": 3, "B": 2, "A": 1}
# tarokk lapok erősorrendje
TAROKK_TO_INT = {
    "I": 1,
    "II": 2,
    "III": 3,
    "IV": 4,
    "V": 5,
    "VI": 6,
    "VII": 7,
    "VIII": 8,
    "IX": 9,
    "X": 10,
    "XI": 11,
    "XII": 12,
    "XIII": 13,
    "XIV": 14,
    "XV": 15,
    "XVI": 16,
    "XVII": 17,
    "XVIII": 18,
    "XIX": 19,
    "XX": 20,
    "XXI": 21,
    "Skíz": 22
}
# a következő lapokat tilos a askartba fektetni
NEM_SKART = ("I", "XXI", "Skíz", "♦K", "♥K", "♣K", "♠K")

# az egyes játékok során a skartból felvehető lapok száma
SKARTBOL = ((0, 2, 2, 2),
            (1, 2, 2, 1),
            (2, 2, 1, 1),
            (3, 1, 1, 1))
# bemondások jele
BEMONDASOK = ("j",      # maga a játék
              "t",      # tulétroá
              "4k",     # négy király
              "d",      # duplajáték
              "i",      # pagátultimó
              "21",     # XXI fogás
              "v")      # volát
# bemondások neve
BEMONDAS_NEV = {"j":  "Játék      ",
                "t":  "tulétroá   ",
                "4k": "négy király",
                "d":  "duplajáték ",
                "i":  "pagátultimó",
                "21": "XXI fogás  ",
                "v":  "volát      "}


def print_cards(cards, in_one_line=13, end_="\n"):
    """Kíirja a játékos kezében levő összes kártyát"""
    cards = cards.copy()
    while True:
        for _ in range(in_one_line):
            if not cards:
                print(end_, end="")
                return
            print(cards[0] + " " * (5 - len(cards[0])), end="\t")
            del cards[0]
        print()


def who_won(on_table, order):
    """Meghatározza, ki vitte el az adott ütést"""
    is_tarokk = any(card in TAROKK for card in on_table)

    if is_tarokk:
        for card in TAROKK:
            if card in on_table:
                winner = order[on_table.index(card)]
                return card, winner
    else:
        color = on_table[0][0]
        for card in LAPOK:
            if card[0] == color and card in on_table:
                winner = order[on_table.index(card)]
                return card, winner
    exit("Nem találtunk győztest")
