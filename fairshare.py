import time

months = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
          "Jul": 7, "Aug": 8, "Sep": 9, "Oct": 10, "Nov": 11, "Dec": 12}
monthdays = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


class Problem(ValueError):
    def __init__(self, message):
        ValueError.__init__(self, message)


class Miscount(Problem):
    def __init__(self, message):
        Problem.__init__(self, "Amount: " + message)


class Misdate(Problem):
    def __init__(self, message):
        Problem.__init__(self, "Date: " + message)


class Stranger(Problem):
    def __init__(self, message):
        Problem.__init__(self, "Person: " + message)


class Paperwork(Problem):
    def __init__(self, path, doing):
        Problem.__init__(self, f"Couldn't {doing} {path}. Check the data folder exists and the file isn't open elsewhere.")


def pounds(cost):
    if cost < 0:
        return "-" + pounds(-cost)
    return "£%d.%02d" % (cost // 100, cost % 100)


def today():
    clock = time.asctime().split()
    return "%s-%02d-%02d" % (clock[4], months[clock[1]], int(clock[2]))


def daysin(monthtyped):
    year, month = int(monthtyped[0:4]), int(monthtyped[5:7])
    if month == 2 and (year % 4 == 0 and year % 100 != 0 or year % 400 == 0):
        return 29
    return monthdays[month - 1]


def price(typed, zerook=False):
    typed = typed.strip().replace("£", "")
    if zerook and typed == "":
        return 0

    parts = (typed + ".").split(".")
    pounds, coins = parts[0], parts[1]
    if len(parts) > 3 or not pounds.isdigit() or not (coins == "" or coins.isdigit()):
        raise Miscount(f"'{typed}' isn't an amount. Use something like 12.50.")
    if len(coins) > 2:
        raise Miscount("use at most 2 decimal places.")

    cost = int(pounds) * 100 + int((coins + "00")[0:2])
    if cost > 1000000 or (cost == 0 and not zerook):
        raise Miscount("amounts go from £0.01 to £10,000.")
    return cost


def readmonth(monthtyped):
    monthtyped = monthtyped.strip()
    if len(monthtyped) != 7 or monthtyped[4] != "-" or not (monthtyped[0:4] + monthtyped[5:7]).isdigit() \
            or not 1 <= int(monthtyped[5:7]) <= 12:
        raise Misdate("months look like 2026-03.")
    return monthtyped


def readdate(when, optional=False):
    when = when.strip()
    if optional and when == "":
        return ""
    if len(when) != 10 or when[7] != "-" or not when[8:10].isdigit():
        raise Misdate("dates look like 2026-03-14.")
    if not 1 <= int(when[8:10]) <= daysin(readmonth(when[0:7])):
        raise Misdate(f"{when} isn't a real date.")
    if when > today():
        raise Misdate("it can't be in the future.")
    return when


def tidy(words, what):
    words = words.strip()
    if words == "" or len(words) > 40 or "|" in words or "," in words:
        raise Problem(f"{what} needs 1 to 40 characters, with no commas.")
    return words


def divvy(cost, weights):
    sharing = [person for person in weights if weights[person] > 0]
    sharing.sort()
    if len(sharing) == 0:
        raise Stranger("pick at least one person to share it.")

    allweight = sum(weights[person] for person in sharing)
    shares = {}
    for person in sharing:
        shares[person] = cost * weights[person] // allweight
    leftover = cost - sum(shares.values())
    for position in range(leftover):
        shares[sharing[position]] += 1
    return shares


def agreed(cost, deal):
    shares = {person: deal[person] for person in deal if deal[person] > 0}
    dealt = sum(shares.values())
    if len(shares) == 0 or dealt != cost:
        raise Miscount(f"the shares add up to {pounds(dealt)}, but the purchase is {pounds(cost)}.")
    return shares


class Housemate:
    def __init__(self, name, arrived, left=""):
        self.name, self.arrived, self.left = name, arrived, left


class Receipt:
    def __init__(self, description, cost, date, category, payer, shares):
        self.description, self.cost, self.date = description, cost, date
        self.category, self.payer, self.shares = category, payer, shares

    @property
    def even(self):
        return self.shares == divvy(self.cost, {person: 1 for person in self.shares})


class Bill:
    def __init__(self, description, cost, category, payer):
        self.description, self.cost, self.category, self.payer = description, cost, category, payer


class House:
    def __init__(self):
        self.residents = {}
        self.receipts = {}
        self.payments = []
        self.bills = {}

    def housemates(self):
        alphabetical = [(self.residents[person].name.lower(), person) for person in self.residents
                        if self.residents[person].left == ""]
        alphabetical.sort()
        return [person for name, person in alphabetical]

    def name(self, person):
        if self.residents[person].left == "":
            return self.residents[person].name
        return self.residents[person].name + " (moved out)"

    def who(self, name):
        for person in self.housemates():
            if self.residents[person].name.lower() == name.strip().lower():
                return person
        raise Stranger(f"nobody called {name.strip()} lives here.")

    def newname(self, name, person=0):
        name = tidy(name, "A name")
        for other in self.housemates():
            if self.residents[other].name.lower() == name.lower() and other != person:
                raise Stranger(f"{name} already lives here.")
        return name

    def arrive(self, name, when):
        person = len(self.residents) + 1
        self.residents[person] = Housemate(self.newname(name), readdate(when))
        return person

    def rename(self, person, name):
        self.residents[person].name = self.newname(name, person)

    def leave(self, person, when):
        leaving, housemate = readdate(when), self.residents[person]
        if leaving < housemate.arrived:
            raise Misdate(f"{housemate.name} moved in on {housemate.arrived}, so they can't move out before that.")
        if self.balances()[person] != 0:
            raise Stranger(f"{housemate.name} has a balance of {pounds(self.balances()[person])}. "
                           "Settle up before they leave.")
        housemate.left = leaving

    def stayed(self, person, month):
        housemate = self.residents[person]
        arrival = max(month + "-01", housemate.arrived)
        departure = month + "-%02d" % daysin(month)
        if housemate.left != "" and housemate.left < departure:
            departure = housemate.left
        if arrival > departure:
            return 0
        return int(departure[8:10]) - int(arrival[8:10]) + 1

    def buy(self, description, cost, when, category, payer, shares, slip=0):
        date, shares = readdate(when), agreed(cost, shares)
        for person in [payer] + list(shares):
            if self.stayed(person, date[0:7]) == 0:
                raise Stranger(f"{self.residents[person].name} didn't live here in {date[0:7]}.")

        if slip == 0:
            slip = max([0] + list(self.receipts)) + 1
        self.receipts[slip] = Receipt(tidy(description, "The description"), cost, date,
                                      tidy(category, "The category").capitalize(), payer, shares)
        return slip

    def pay(self, giver, getter, cost, when):
        if giver == getter:
            raise Stranger("someone can't pay themselves.")
        self.payments.append((giver, getter, cost, readdate(when)))

    def balances(self):
        balance = {person: 0 for person in self.residents}
        for receipt in self.receipts.values():
            balance[receipt.payer] += receipt.cost
            for person in receipt.shares:
                balance[person] -= receipt.shares[person]

        for giver, getter, cost, date in self.payments:
            balance[giver] += cost
            balance[getter] -= cost
        return balance

    def search(self, words="", category="", payer=0, start="", end="", bycost=False):
        matches = []
        for slip, receipt in self.receipts.items():
            if words.lower() in receipt.description.lower() and category.lower() in ["", receipt.category.lower()] \
                    and payer in [0, receipt.payer] and start <= receipt.date and (end == "" or receipt.date <= end):
                if bycost:
                    matches.append((receipt.cost, slip))
                else:
                    matches.append((receipt.date, slip))
        matches.sort()
        return [slip for order, slip in matches]

    def addbill(self, description, cost, category, payer):
        description = tidy(description, "The bill name")
        self.bills[description] = Bill(description, cost, tidy(category, "The category"), payer)

    def dropbill(self, description):
        if description.strip() not in self.bills:
            raise Problem(f"There's no regular bill called {description.strip()}.")
        del self.bills[description.strip()]

    def rentday(self, monthtyped):
        month = readmonth(monthtyped)
        if month + "-01" > today():
            raise Misdate(f"{month} hasn't started yet.")
        if len(self.bills) == 0:
            raise Problem("There are no regular bills yet. Add one first.")

        stayed = {person: self.stayed(person, month) for person in self.residents}
        for bill in self.bills.values():
            if stayed[bill.payer] == 0:
                raise Stranger(f"{self.residents[bill.payer].name} didn't live here in {month}, so can't pay the {bill.description}.")
            for receipt in self.receipts.values():
                if receipt.description == bill.description and receipt.date[0:7] == month:
                    raise Problem(f"The {bill.description} for {month} is already in.")

        parttimers = [self.residents[person].name for person in stayed
                      if 0 < stayed[person] < daysin(month)]
        for bill in self.bills.values():
            self.buy(bill.description, bill.cost, month + "-01", bill.category, bill.payer,
                     divvy(bill.cost, stayed))
        if len(parttimers) > 0:
            return f"Added {month}'s bills. {', '.join(parttimers)} only lived here part of the month, so they pay for their days."
        return f"Added {month}'s bills, split equally."

    def outgoings(self, monthtyped):
        month = readmonth(monthtyped)
        totals = {}
        for receipt in self.receipts.values():
            if receipt.date[0:7] == month:
                totals[receipt.category] = totals.get(receipt.category, 0) + receipt.cost
        return totals


def whopayswho(balances):
    tab = dict(balances)
    transfers = []
    while True:
        owed = [(tab[person], person) for person in tab if tab[person] > 0]
        owing = [(-tab[person], person) for person in tab if tab[person] < 0]
        if len(owed) == 0:
            return transfers

        owed.sort()
        owing.sort()
        credit, creditor = owed[len(owed) - 1]
        debt, debtor = owing[len(owing) - 1]
        cost = min(credit, debt)

        transfers.append((debtor, creditor, cost))
        tab[creditor] -= cost
        tab[debtor] += cost


def shortest(balances, start=0):
    if isinstance(balances, dict):
        balances = [balances[person] for person in balances]
    while start < len(balances) and balances[start] == 0:
        start += 1
    if start == len(balances):
        return 0

    fewest = len(balances)
    for other in range(start + 1, len(balances)):
        if balances[other] * balances[start] < 0:
            balances[other] += balances[start]
            fewest = min(fewest, 1 + shortest(balances, start + 1))
            balances[other] -= balances[start]
    return fewest


def save(house, path="data/ledger.txt"):
    lines = []
    for person, housemate in house.residents.items():
        lines.append(f"member|{person}|{housemate.name}|{housemate.arrived}|{housemate.left}")
    for slip, receipt in house.receipts.items():
        shares = [f"{person}:{share}" for person, share in receipt.shares.items()]
        lines.append(f"expense|{slip}|{receipt.description}|{receipt.cost}|{receipt.date}|"
                     f"{receipt.category}|{receipt.payer}|{','.join(shares)}")
    for payment in house.payments:
        lines.append("payment|%d|%d|%d|%s" % payment)
    for bill in house.bills.values():
        lines.append(f"bill|{bill.description}|{bill.cost}|{bill.category}|{bill.payer}")

    try:
        book = open(path, "w")
        book.write("\n".join(lines) + "\n")
        book.close()
    except IOError:
        raise Paperwork(path, "save to")


def load(path="data/ledger.txt"):
    try:
        lines = [line.strip().split("|") for line in open(path, "r")]
    except IOError:
        if path == "data/ledger.txt":
            return load("data/sample_ledger.txt")[0], "First time here, so Vanessa's house is loaded as an example. Save to keep it."
        return House(), ""

    house, skipped = House(), []
    for line in range(len(lines)):
        fields = lines[line]
        try:
            if fields[0] == "member":
                house.residents[int(fields[1])] = Housemate(fields[2], fields[3], fields[4])
            if fields[0] == "expense":
                shares = {}
                for pair in fields[7].split(","):
                    person, share = pair.split(":")
                    shares[int(person)] = int(share)
                agreed(int(fields[3]), shares)
                for person in [int(fields[6])] + list(shares):
                    if person not in house.residents:
                        raise KeyError(person)
                house.receipts[int(fields[1])] = Receipt(fields[2], int(fields[3]), fields[4], fields[5], int(fields[6]), shares)
            if fields[0] == "payment":
                if int(fields[1]) not in house.residents or int(fields[2]) not in house.residents:
                    raise KeyError("payment between unknown people")
                house.payments.append((int(fields[1]), int(fields[2]), int(fields[3]), fields[4]))
            if fields[0] == "bill":
                if int(fields[4]) not in house.residents:
                    raise KeyError("bill paid by an unknown person")
                house.bills[fields[1]] = Bill(fields[1], int(fields[2]), fields[3], int(fields[4]))
            if fields[0] not in ["member", "expense", "payment", "bill", ""]:
                raise ValueError("unknown kind of line")
        except (ValueError, IndexError, KeyError):
            skipped.append(str(line + 1))

    if len(skipped) == 0:
        return house, ""
    try:
        backup = open(path + ".broken", "w")
        for fields in lines:
            backup.write("|".join(fields) + "\n")
        backup.close()
    except IOError:
        return house, f"Skipped line {', '.join(skipped)} of {path}, and couldn't save a backup copy."
    return house, f"Skipped line {', '.join(skipped)} of {path} because it didn't make sense. The original is in {path}.broken."


def export(house, path="data/payment_plan.csv"):
    try:
        sheet = open(path, "w")
        sheet.write("From,To,Amount\n")
        for giver, getter, cost in whopayswho(house.balances()):
            sheet.write(f"{house.name(giver)},{house.name(getter)},{pounds(cost)[1:]}\n")
        sheet.close()
    except IOError:
        raise Paperwork(path, "write")
