import tkinter as tk
from tkinter import messagebox

import fairshare
from fairshare import Problem, pounds, today

background, paper, ink, muted, red = "#f3f4f6", "#ffffff", "#111827", "#6b7280", "#b91c1c"
font = "Helvetica"


class Window(tk.Frame):
    def __init__(self, master, house, path="data/ledger.txt"):
        tk.Frame.__init__(self, master, bg=background)
        self.house, self.path = house, path
        self.editing, self.bycost, self.boxes, self.shown = 0, False, {}, []
        master.title("FairShare")
        master.configure(bg=background)
        master.protocol("WM_DELETE_WINDOW", self.close)
        master.bind("<Control-s>", lambda event: self.run(self.save))
        if master.tk.call("tk", "windowingsystem") == "aqua":
            master.bind("<Command-s>", lambda event: self.run(self.save))
        self.pack(fill="both", expand=True, padx=18, pady=14)

        header = tk.Frame(self, bg=background)
        header.pack(fill="x")
        tk.Label(header, text="FairShare", font=(font, 24, "bold"), bg=background, fg=ink).pack(side="left")
        tk.Label(header, text="   Vanessa's house", font=(font, 15), bg=background, fg=muted).pack(side="left")
        tk.Button(header, text="Save", width=10, command=lambda: self.run(self.save)).pack(side="right")
        self.status = tk.Label(self, text="", font=(font, 12), bg=background, fg=muted, anchor="w")
        self.status.pack(fill="x", pady=(2, 8))

        left, right = tk.Frame(self, bg=background), tk.Frame(self, bg=background)
        left.pack(side="left", fill="y")
        right.pack(side="left", fill="both", expand=True, padx=(14, 0))

        people = self.card(left, "People")
        self.peoplebox = self.listbox(people, 5)
        self.fields(people, [("Name", 14), ("On date", 11)])
        self.buttons(people, [("Moved in", self.arrive), ("Rename", self.rename), ("Moved out", self.leave)])

        self.owedbox = self.listbox(self.card(left, "Balances"), 5)

        payment = self.card(left, "Record a payment")
        self.fields(payment, [("From", 8), ("To", 8), ("Amount £", 7)])
        self.buttons(payment, [("Record payment", self.paidback)])

        settle = self.card(left, "Settle up")
        self.planbox = self.listbox(settle, 4)
        self.buttons(settle, [("Work it out", self.settle), ("Mark all paid", self.allpaid), ("Export", self.export)])

        form = self.card(right, "")
        self.heading = form.winfo_children()[0]
        self.fields(form, [("Description", 26), ("Amount", 9), ("Date", 11), ("Category", 12)])
        choices = tk.Frame(form, bg=paper)
        choices.pack(fill="x", pady=6)
        self.payerbox = self.listbox(self.labelled(choices, "Paid by"), 4, "browse", 18)
        self.sharerbox = self.listbox(self.labelled(choices, "Split between (click each)"), 4, "multiple", 22)
        uneven = self.labelled(choices, "Uneven split (optional)")
        self.boxes["Shares"] = tk.Entry(uneven, width=22)
        self.boxes["Shares"].pack(anchor="w")
        tk.Label(uneven, text="e.g. 4.00, 6.00 in list order", font=(font, 11), bg=paper, fg=muted).pack(anchor="w")
        self.buttons(form, [("Save purchase", self.buy), ("Clear", self.clear)])

        bills = self.card(right, "Regular bills, shared by days lived each month")
        self.billbox = self.listbox(bills, 3, "browse", 60)
        self.fields(bills, [("Bill", 14), ("Monthly £", 9), ("Paid by", 10), ("Month", 8)])
        self.buttons(bills, [("Save bill", self.addbill), ("Remove selected bill", self.dropbill),
                             ("Add that month's bills", self.rentday)])

        receipts = self.card(right, "Purchases")
        self.fields(receipts, [("Search", 14), ("In category", 10), ("Paid by name", 10), ("From date", 10), ("To date", 10)])
        self.buttons(receipts, [("Filter", self.table), ("Sort by date or amount", self.flip),
                                ("Edit selected", self.edit), ("Delete selected", self.scrap)])
        self.receiptbox = self.listbox(receipts, 10, "browse", 84)

        self.clear()
        self.refresh()

    def card(self, parent, title):
        frame = tk.Frame(parent, bg=paper, padx=12, pady=10, highlightbackground="#e5e7eb", highlightthickness=1)
        frame.pack(fill="both", expand=True, pady=(0, 10))
        tk.Label(frame, text=title, font=(font, 14, "bold"), bg=paper, fg=ink).pack(anchor="w", pady=(0, 4))
        return frame

    def labelled(self, parent, label):
        column = tk.Frame(parent, bg=paper)
        column.pack(side="left", anchor="n", padx=(0, 10))
        tk.Label(column, text=label, font=(font, 11), bg=paper, fg=muted).pack(anchor="w")
        return column

    def fields(self, parent, widths):
        row = tk.Frame(parent, bg=paper)
        row.pack(fill="x", pady=2)
        for label, width in widths:
            self.boxes[label] = tk.Entry(self.labelled(row, label), width=width)
            self.boxes[label].pack(anchor="w")

    def buttons(self, parent, actions):
        row = tk.Frame(parent, bg=paper)
        row.pack(fill="x", pady=(6, 0))
        for label, action in actions:
            tk.Button(row, text=label, command=lambda chosen=action: self.run(chosen)).pack(side="left", padx=(0, 4))

    def listbox(self, parent, height, mode="browse", width=30):
        box = tk.Listbox(parent, height=height, width=width, selectmode=mode, exportselection=False,
                         font=("Courier", 12), relief="flat", highlightthickness=1, highlightbackground="#e5e7eb")
        box.pack(anchor="w", fill="x")
        return box

    def run(self, action):
        try:
            self.status["text"], self.status["fg"] = action(), muted
        except Problem as problem:
            self.status["text"], self.status["fg"] = str(problem), red

    def read(self, label):
        return self.boxes[label].get().strip()

    def fill(self, label, text):
        self.boxes[label].delete(0, "end")
        self.boxes[label].insert(0, text)

    def selected(self, listbox, shown, what):
        if len(listbox.curselection()) == 0:
            raise Problem(f"Click {what} first.")
        return shown[listbox.curselection()[0]]

    def refresh(self):
        self.people = self.house.housemates()
        self.shownbills = list(self.house.bills)
        balances = self.house.balances()
        for box in [self.peoplebox, self.payerbox, self.sharerbox, self.owedbox, self.billbox]:
            box.delete(0, "end")
        for bill in self.house.bills.values():
            self.billbox.insert("end", "%-16s %10s a month, paid by %s" % (bill.description, pounds(bill.cost),
                                                                         self.house.name(bill.payer)))

        for person in self.people:
            name = self.house.name(person)
            for box in [self.peoplebox, self.payerbox, self.sharerbox]:
                box.insert("end", name)
            note = "is owed"
            if balances[person] < 0:
                note = "owes"
            if balances[person] == 0:
                note = "is square"
            self.owedbox.insert("end", "%-9s %-8s %9s" % (name, note, pounds(abs(balances[person]))))
        return self.table()

    def table(self):
        payer = 0
        if self.read("Paid by name") != "":
            payer = self.house.who(self.read("Paid by name"))
        self.shown = self.house.search(self.read("Search"), self.read("In category"), payer,
                                       fairshare.readdate(self.read("From date"), True),
                                               fairshare.readdate(self.read("To date"), True), self.bycost)

        self.receiptbox.delete(0, "end")
        total = 0
        for slip in self.shown:
            receipt = self.house.receipts[slip]
            total += receipt.cost
            split = "equal"
            if not receipt.even:
                split = "uneven"
            self.receiptbox.insert("end", "%3d  %s  %-26.26s %-10.10s %-9.9s %10s  %s" % (
                slip, receipt.date, receipt.description, receipt.category,
                self.house.name(receipt.payer), pounds(receipt.cost), split))
        return f"Showing {len(self.shown)} purchases, {pounds(total)} in total."

    def flip(self):
        self.bycost = not self.bycost
        return self.table()

    def changed(self, message):
        self.master.title("FairShare (not saved)")
        self.refresh()
        return message

    def arrive(self):
        self.house.arrive(self.read("Name"), self.read("On date"))
        self.fill("Name", "")
        return self.changed("Welcome to the house.")

    def rename(self):
        self.house.rename(self.selected(self.peoplebox, self.people, "a name"), self.read("Name"))
        self.fill("Name", "")
        return self.changed("Renamed.")

    def leave(self):
        self.house.leave(self.selected(self.peoplebox, self.people, "a name"), self.read("On date"))
        return self.changed("Moved out. Their name stays on old purchases.")

    def clear(self):
        self.editing = 0
        self.heading["text"] = "Add a purchase"
        for label, text in [("Description", ""), ("Amount", ""), ("Date", today()), ("Category", "Groceries"),
                            ("Shares", ""), ("On date", today()), ("Month", today()[0:7])]:
            self.fill(label, text)
        self.payerbox.selection_clear(0, "end")
        self.sharerbox.selection_clear(0, "end")
        return ""

    def buy(self):
        cost = fairshare.price(self.read("Amount"))
        payer = self.selected(self.payerbox, self.people, "who paid")
        sharers = [self.people[position] for position in self.sharerbox.curselection()]
        shares = fairshare.divvy(cost, {person: 1 for person in sharers})

        if self.read("Shares") != "":
            amounts = self.read("Shares").split(",")
            if len(amounts) != len(sharers):
                raise Problem("Type one share for each person you clicked, in list order.")
            agreed = {}
            for position in range(len(sharers)):
                agreed[sharers[position]] = fairshare.price(amounts[position], True)
            shares = fairshare.agreed(cost, agreed)

        self.house.buy(self.read("Description"), cost, self.read("Date"),
                       self.read("Category"), payer, shares, self.editing)
        self.clear()
        return self.changed("Purchase saved.")

    def edit(self):
        self.clear()
        self.editing = self.selected(self.receiptbox, self.shown, "a purchase")
        receipt = self.house.receipts[self.editing]
        self.heading["text"] = f"Editing purchase {self.editing}"
        for label, text in [("Description", receipt.description), ("Amount", pounds(receipt.cost)[1:]),
                            ("Date", receipt.date), ("Category", receipt.category)]:
            self.fill(label, text)

        agreed = []
        for position in range(len(self.people)):
            if self.people[position] == receipt.payer:
                self.payerbox.selection_set(position)
            if self.people[position] in receipt.shares:
                self.sharerbox.selection_set(position)
                agreed.append(pounds(receipt.shares[self.people[position]])[1:])
        if not receipt.even:
            self.fill("Shares", ", ".join(agreed))
        return "Change what you need, then press Save purchase."

    def scrap(self):
        slip = self.selected(self.receiptbox, self.shown, "a purchase")
        receipt = self.house.receipts[slip]
        if not messagebox.askyesno("FairShare", f"Delete {receipt.description} ({pounds(receipt.cost)} on {receipt.date})?"):
            return "Kept it."
        del self.house.receipts[slip]
        return self.changed("Deleted.")

    def paidback(self):
        self.house.pay(self.house.who(self.read("From")), self.house.who(self.read("To")),
                       fairshare.price(self.read("Amount £")), today())
        for label in ["From", "To", "Amount £"]:
            self.fill(label, "")
        return self.changed("Payment recorded.")

    def settle(self):
        self.planbox.delete(0, "end")
        for giver, getter, cost in fairshare.whopayswho(self.house.balances()):
            self.planbox.insert("end", f"{self.house.name(giver)} pays {self.house.name(getter)} {pounds(cost)}")
        return f"{self.planbox.size()} payments settle everything."

    def allpaid(self):
        for giver, getter, cost in fairshare.whopayswho(self.house.balances()):
            self.house.pay(giver, getter, cost, today())
        self.planbox.delete(0, "end")
        return self.changed("Done. Everyone's square now.")

    def export(self):
        fairshare.export(self.house)
        return "Saved the plan to data/payment_plan.csv"

    def addbill(self):
        self.house.addbill(self.read("Bill"), fairshare.price(self.read("Monthly £")),
                           "Bills", self.house.who(self.read("Paid by")))
        for label in ["Bill", "Monthly £", "Paid by"]:
            self.fill(label, "")
        return self.changed("Bill saved. It'll be included next time you add a month of bills.")

    def dropbill(self):
        self.house.dropbill(self.selected(self.billbox, self.shownbills, "a bill"))
        return self.changed("Bill removed.")

    def rentday(self):
        return self.changed(self.house.rentday(self.read("Month")))

    def save(self):
        fairshare.save(self.house, self.path)
        self.master.title("FairShare")
        return f"Saved to {self.path}"

    def close(self):
        if self.master.title() == "FairShare (not saved)":
            answer = messagebox.askyesnocancel("FairShare", "Save your changes before closing?")
            if answer is None:
                return
            if answer:
                try:
                    self.save()
                except Problem as problem:
                    self.status["text"], self.status["fg"] = str(problem), red
                    return
        self.master.destroy()


if __name__ == "__main__":
    house, warning = fairshare.load()
    app = Window(tk.Tk(), house)
    app.status["text"] = warning
    app.mainloop()
