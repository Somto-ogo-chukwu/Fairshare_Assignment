import os
import time

import fairshare
from cli import Menu
from fairshare import Problem

scratch = "data/test_scratch.txt"


def vanessas(arrived="2026-01-01"):
    house = fairshare.House()
    for name in ["Dara", "Nsugbe", "Vanessa"]:
        house.arrive(name, arrived)
    return house


def everyone(people):
    return {person: 1 for person in people}


def dice(seed):
    while True:
        seed = (seed * 1103515245 + 12345) % 2147483648
        yield seed


def madeup(size, howmany, seed=1):
    rolls = dice(seed)
    house = fairshare.House()
    for number in range(size):
        house.arrive(f"Housemate {number}", "2026-01-01")
    for count in range(howmany):
        sharers = [person for person in house.residents if next(rolls) % 2 == 0] + [size]
        cost = next(rolls) % 20000 + 1
        house.buy("Shop", cost, "2026-01-01", "Groceries", next(rolls) % size + 1,
                  fairshare.divvy(cost, everyone(sharers)))
    return house


def complaint(action):
    try:
        action()
    except Problem as problem:
        return str(problem)
    return "no complaint"


def typeinto(keys, house):
    screen = []
    keys = iter(keys)
    try:
        Menu(house, scratch, lambda question: next(keys), screen.append).run()
    except StopIteration:
        screen.append("(out of keys)")
    return str(screen)


def amountsanddates():
    assert fairshare.price("12.5") == 1250 and fairshare.price("£12.50") == 1250
    assert fairshare.price("0.10") + fairshare.price("0.20") == fairshare.price("0.30")
    for typed, words in [("0", "£0.01 to"), ("-5", "isn't an amount"), ("abc", "isn't an amount"),
                         ("1.234", "2 decimal"), ("10000.01", "£10,000")]:
        assert words in complaint(lambda: fairshare.price(typed))

    assert fairshare.readdate("2024-02-29") == "2024-02-29"
    assert fairshare.daysin("2000-02") == 29 and fairshare.daysin("2100-02") == 28 and fairshare.daysin("2026-02") == 28
    for when, words in [("31/01/2026", "look like"), ("2026-02-29", "real date"), ("2099-01-01", "future")]:
        assert words in complaint(lambda: fairshare.readdate(when))


def sharingcosts():
    assert fairshare.divvy(3000, everyone([1, 2, 3])) == {1: 1000, 2: 1000, 3: 1000}
    assert fairshare.divvy(1000, everyone([3, 1, 2])) == {1: 334, 2: 333, 3: 333}
    for cost in range(1, 300):
        for people in range(1, 8):
            assert sum(fairshare.divvy(cost, everyone(range(people))).values()) == cost

    assert fairshare.agreed(1000, {1: 700, 2: 300, 3: 0}) == {1: 700, 2: 300}
    assert "add up to £9.00" in complaint(lambda: fairshare.agreed(1000, {1: 500, 2: 400}))


def peopleandbalances():
    house = vanessas()
    assert "already lives here" in complaint(lambda: house.arrive("vanessa", "2026-02-01"))
    pizza = house.buy("Pizza", 900, "2026-01-05", "takeaway", 1, {1: 450, 2: 450})
    assert house.receipts[pizza].category == "Takeaway"
    house.rename(1, "Daz")
    assert "balance of £4.50" in complaint(lambda: house.leave(1, "2026-02-01"))

    assert "add up to" in complaint(lambda: house.buy("Pizza", 600, "2026-01-06", "Takeaway", 2, {1: 200}, pizza))
    house.buy("Pizza", 600, "2026-01-06", "Takeaway", 2, {1: 200, 2: 400}, pizza)
    house.pay(3, 1, 100, "2026-01-06")
    assert house.balances() == {1: -300, 2: 200, 3: 100}

    del house.receipts[pizza]
    house.pay(1, 3, 100, "2026-01-06")
    assert "can't move out before" in complaint(lambda: house.leave(3, "2025-12-31"))
    house.leave(3, "2026-01-20")
    assert house.name(3) == "Vanessa (moved out)"
    assert "didn't live here in 2026-02" in complaint(lambda: house.buy("Milk", 100, "2026-02-01", "Groceries", 1, {3: 100}))

    for seed in range(1, 21):
        assert sum(madeup(6, 200, seed).balances().values()) == 0


def billsbydays():
    house = vanessas("2026-09-01")
    house.arrive("Zara", "2026-09-21")
    house.addbill("Rent", 160000, "Rent", 3)

    message = house.rentday("2026-09")
    assert "Zara only lived here part of the month" in message
    assert house.receipts[1].shares == {1: 48000, 2: 48000, 3: 48000, 4: 16000}

    assert "already in" in complaint(lambda: house.rentday("2026-09"))
    assert "hasn't started" in complaint(lambda: house.rentday("2099-01"))
    assert "didn't live here in 2026-08" in complaint(lambda: house.rentday("2026-08"))
    house.dropbill("Rent")
    assert "no regular bills" in complaint(lambda: house.rentday("2026-10"))


def searchandtotals():
    house = vanessas()
    house.buy("Milk", 500, "2026-05-01", "Groceries", 1, {1: 500})
    house.buy("Electric", 4000, "2026-06-05", "Bills", 2, {2: 4000})
    house.buy("Milkshake", 1500, "2026-06-03", "Takeaway", 1, {3: 1500})
    assert house.search("MILK") == [1, 3]
    assert house.search(category="bills") == [2]
    assert house.search(payer=1, start="2026-06-01") == [3]
    assert house.search(bycost=True) == [1, 3, 2]
    assert house.outgoings("2026-06") == {"Bills": 4000, "Takeaway": 1500}


def settlingup():
    for seed in range(1, 201):
        balances = madeup(seed % 9 + 2, 30, seed).balances()
        transfers = fairshare.whopayswho(balances)
        unsquare = len([person for person in balances if balances[person] != 0])
        assert len(transfers) == 0 or len(transfers) < unsquare
        for giver, getter, cost in transfers:
            balances[giver] += cost
            balances[getter] -= cost
        assert set(balances.values()) == {0}

    tricky = {1: -7, 2: 7, 3: -4, 4: -4, 5: 8}
    assert len(fairshare.whopayswho(tricky)) == 4 and fairshare.shortest(tricky) == 3

    started = time.time()
    fairshare.whopayswho(madeup(10, 1000).balances())
    assert time.time() - started < 1.0


def savingandloading():
    house = madeup(5, 40)
    house.pay(1, 2, 250, "2026-01-01")
    house.addbill("Broadband", 3200, "Bills", 2)
    fairshare.save(house, scratch)
    reloaded = fairshare.load(scratch)[0]
    assert reloaded.balances() == house.balances() and list(reloaded.bills) == ["Broadband"]
    assert fairshare.load("data/no_such_file.txt")[0].residents == {}

    notes = open(scratch, "w")
    notes.write("member|1|Vanessa|2026-01-01|\nexpense|1|Milk|100|2026-01-01|Groceries|1|1:99\n"
                "expense|2|Bread|100|2026-01-01|Groceries|1|1:100\nnonsense\n")
    notes.close()
    house, warning = fairshare.load(scratch)
    assert list(house.receipts) == [2] and "Skipped line 2, 4" in warning
    assert "Couldn't save" in complaint(lambda: fairshare.save(house, "no_such_folder/ledger.txt"))

    fairshare.export(fairshare.load("data/sample_ledger.txt")[0], scratch)
    assert [line for line in open(scratch)][1] == "Vanessa,Dara,112.74\n"


def textmenu():
    screen = typeinto(["7x", "1", "1", "nsugbe", "Zara", "", "0", "n"], vanessas())
    assert "not one of the choices" in screen and "already lives here" in screen

    house = vanessas()
    screen = typeinto(["2", "Milk", "abc", "3", "2099-01-01", "2026-06-01", "", "1", "all", "n", "0", "y"], house)
    assert "isn't an amount" in screen and "future" in screen
    assert fairshare.load(scratch)[0].receipts[1].shares == {1: 100, 2: 100, 3: 100}

    typeinto(["5", "1", "1", "Gift", "10", "", "", "1", "1 2", "y", "3", "4", "y", "4", "6", "0", "n"], house)
    assert house.receipts[1].shares == {1: 400, 2: 600}
    typeinto(["5", "1", "2", "n", "0", "n"], house)
    assert list(house.receipts) == [1]
    typeinto(["5", "1", "2", "y", "0", "n"], house)
    assert house.receipts == {}

    house.buy("Shop", 3000, "2026-06-01", "Groceries", 1, fairshare.divvy(3000, everyone([1, 2, 3])))
    screen = typeinto(["4", "sho", "", "Dara", "", "", "amount", "7", "2", "1", "5", "", "6", "n", "y"], house)
    assert "1 shown, £30.00 in total" in screen and "Vanessa pays Dara £10.00" in screen
    assert set(house.balances().values()) == {0}


def windowtest():
    import tkinter
    import gui
    root = tkinter.Tk()
    root.withdraw()
    house = vanessas()
    app = gui.Window(root, house, scratch)

    app.fill("Name", "nsugbe")
    app.run(app.arrive)
    assert "already lives here" in app.status["text"]

    app.fill("Description", "Shop")
    app.fill("Amount", "30")
    app.payerbox.selection_set(0)
    app.sharerbox.selection_set(0, "end")
    app.run(app.buy)
    assert house.balances() == {1: 2000, 2: -1000, 3: -1000}

    app.receiptbox.selection_set(0)
    gui.messagebox.askyesno = lambda *details: False
    app.run(app.scrap)
    assert app.status["text"] == "Kept it." and len(house.receipts) == 1

    app.run(app.settle)
    assert app.planbox.get(0) == "Vanessa pays Dara £10.00"
    app.run(app.allpaid)
    assert set(house.balances().values()) == {0}

    for label, text in [("Bill", "Broadband"), ("Monthly £", "32"), ("Paid by", "Dara"), ("Month", "2026-10")]:
        app.fill(label, text)
    app.run(app.addbill)
    app.fill("Month", "2026-10")
    app.run(app.rentday)
    assert "Added 2026-10's bills" in app.status["text"]
    root.destroy()


def race(trials=200):
    rolls = dice(1)
    print("\npeople  greedy was best  brute force ms")
    for size in range(3, 9):
        wins = 0
        started = time.time()
        for trial in range(trials):
            nudges = [next(rolls) % 19 - 9 for person in range(size - 1)]
            balances = dict(enumerate(nudges + [-sum(nudges)]))
            wins += len(fairshare.whopayswho(balances)) == fairshare.shortest(balances)
        print("%6d  %14.1f%%  %14.3f" % (size, 100 * wins / trials, 1000 * (time.time() - started) / trials))


if __name__ == "__main__":
    tests = [amountsanddates, sharingcosts, peopleandbalances,
             billsbydays, searchandtotals, settlingup,
             savingandloading, textmenu]
    try:
        import tkinter
        tests.append(windowtest)
    except ImportError:
        print("No tkinter here, so the window test is skipped.")

    for test in tests:
        test()
    for leftover in [scratch, scratch + ".broken"]:
        if os.path.exists(leftover):
            os.remove(leftover)
    print(f"All {len(tests)} tests passed.")
    race()
