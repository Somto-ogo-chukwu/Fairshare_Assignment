import fairshare
from fairshare import Problem, pounds, today


def choose(answer, choices):
    if answer not in choices:
        
        raise Problem("That's not one of the choices.")
    return answer

class Menu:
    def __init__(self, house, path="data/ledger.txt", read=input, write=print):
        self.house, self.path, self.read, self.write = house, path, read, write
        self.menu = {"1": ("People", self.people), "2": ("Add a purchase", self.shop),
                     
                     "3": ("See everything", self.everything), "4": ("Search purchases", self.search),
                     "5": ("Edit or delete a purchase", self.fix), "6": ("Settle up", self.settle),
                     "7": ("Record a payment", self.paidback), "8": ("Spending by category", self.outgoings),
                     
                     "9": ("Save", self.save), "10": ("Add a month of regular bills", self.rentday),
                     
                     "11": ("Change the regular bills", self.changebills)}

    def ask(self, question, check=str, default=""):
        while True:
            
            hint = ""
            if default != "":
              
                hint = f" [{default}]"
            answer = self.read(f"{question}{hint}: ").strip()
            if answer == "":
               
                answer = default
            try:
                return check(answer)
                
            except Problem as problem:
                self.write(f"  {problem}")

    def yes(self, question):
        
        return self.ask(question + " (y/n)", str, "n").lower() in ["y", "yes"]

    def pick(self, question, many=False):
       
        housemates = self.house.housemates()
        for number in range(len(housemates)):
            
            self.write(f"  {number + 1}. {self.house.name(housemates[number])}")

        def check(answer):
            if many and answer == "all":
                return housemates
           
            numbers = answer.replace(",", " ").split()
           
            for number in numbers:
                choose(number, [str(position + 1) for position in range(len(housemates))])
            if len(numbers) == 0 or (len(numbers) > 1 and not many):
            
                raise Problem("Type one number from the list.")
            chosen = [housemates[int(number) - 1] for number in numbers]
            if many:
           
                return chosen
            return chosen[0]

        default = ""
        if many:
        
            default = "all"
        return self.ask(question, check, default)

    def run(self):
        self.write("FairShare for Vanessa's house.")
       
        choice = ""
        while choice != "0":
            self.write("")
       
            for key in self.menu:
                self.write(f"{key}. {self.menu[key][0]}")
            choice = self.ask("Choose (0 to quit)", lambda answer: choose(answer, list(self.menu) + ["0"]))
            try:
                if choice != "0":
                    self.menu[choice][1]()
            except Problem as problem:
                self.write(f"  {problem}")

        try:
            if self.yes("Save before you go?"):
                self.save()
        except Problem as problem:
        
            self.write(f"  {problem}")
        self.write("Bye.")

    def table(self, slips):
        total = 0
      
        for slip in slips:
            receipt = self.house.receipts[slip]
          
            total += receipt.cost
            self.write("  %3d  %s  %-26s %-10s %-10s %10s" % (slip, receipt.date, receipt.description,
                       receipt.category, self.house.name(receipt.payer), pounds(receipt.cost)))
        self.write(f"  {len(slips)} shown, {pounds(total)} in total")

    def everything(self):
        self.table(self.house.search())
        for giver, getter, cost, date in self.house.payments:
     
            self.write(f"  {date}  {self.house.name(giver)} paid {self.house.name(getter)} {pounds(cost)}")
        balances = self.house.balances()
        for person in self.house.housemates():
         
            self.write("  %-20s %10s" % (self.house.name(person), pounds(balances[person])))

    def people(self):
        choice = self.ask("1 someone moved in, 2 rename, 3 someone moved out", lambda answer: choose(answer, ["1", "2", "3"]))
        
        if choice == "1":
            name = self.ask("Name", lambda answer: self.house.newname(answer))
            self.house.arrive(name, self.ask("Moved in on", fairshare.readdate, today()))
       
        if choice == "2":
        
            person = self.pick("Who")
            self.ask("New name", lambda answer: self.house.rename(person, answer))
        
        if choice == "3":
     
            self.house.leave(self.pick("Who"), self.ask("Moved out on", fairshare.readdate, today()))
        self.write("  Done.")

    
    def form(self, slip=0):
        starts = ["", "", today(), "Groceries"]
      
        if slip != 0:
       
            old = self.house.receipts[slip]
            starts = [old.description, pounds(old.cost)[1:], old.date, old.category]

       
        description = self.ask("Description", lambda answer: fairshare.tidy(answer, "The description"), starts[0])
        
        cost = self.ask("Amount in £", fairshare.price, starts[1])
       
        date = self.ask("Date (YYYY-MM-DD)", fairshare.readdate, starts[2])
      
        category = self.ask("Category (Groceries, Bills, Household, Rent, Takeaway, Transport, Other)", str, starts[3])
       
        payer = self.pick("Who paid")
       
        sharers = self.pick("Who shares it", many=True)

        shares = fairshare.divvy(cost, {person: 1 for person in sharers})
        while self.yes("Split it unevenly?"):
            agreed = {}
            for person in sharers:
                agreed[person] = self.ask(f"  {self.house.name(person)}'s share in £",
                                          lambda answer: fairshare.price(answer, True))
            try:
                shares = fairshare.agreed(cost, agreed)
                break
            except Problem as problem:
                self.write(f"  {problem} Try again.")

        self.house.buy(description, cost, date, category, payer, shares, slip)
        self.write("  Saved.")

    def shop(self):
        self.form()

    def search(self):
        self.write("Press Enter to skip any question.")
        words = self.ask("Words in the description")
        category = self.ask("Category")
        payer = self.ask("Paid by", lambda answer: answer and self.house.who(answer) or 0)
        start = self.ask("From date", lambda answer: fairshare.readdate(answer, True))
        end = self.ask("To date", lambda answer: fairshare.readdate(answer, True))
        bycost = self.ask("Sort by date or amount", lambda answer: choose(answer, ["date", "amount"]), "date") == "amount"
        self.table(self.house.search(words, category, payer, start, end, bycost))

    def fix(self):
        self.table(self.house.search())
        slip = int(self.ask("Purchase number", lambda answer: choose(answer, [str(key) for key in self.house.receipts])))
        if self.ask("1 edit, 2 delete", lambda answer: choose(answer, ["1", "2"])) == "1":
            self.form(slip)
        else:
            receipt = self.house.receipts[slip]
            if self.yes(f"Delete {receipt.description} ({pounds(receipt.cost)} on {receipt.date})?"):
                del self.house.receipts[slip]
                self.write("  Deleted.")
            else:
                self.write("  Kept it.")

    def settle(self):
        transfers = fairshare.whopayswho(self.house.balances())
        for giver, getter, cost in transfers:
            self.write(f"  {self.house.name(giver)} pays {self.house.name(getter)} {pounds(cost)}")
        if len(transfers) > 0 and self.yes("Save this plan as a CSV file?"):
            fairshare.export(self.house)
            self.write("  Saved data/payment_plan.csv")
        if len(transfers) > 0 and self.yes("Has everyone paid?"):
            for giver, getter, cost in transfers:
                self.house.pay(giver, getter, cost, today())
            self.write("  Done. Everyone's square now.")

    def paidback(self):
        payer, getter = self.pick("Who paid"), self.pick("Who got the money")
       
        cost = self.ask("Amount in £", fairshare.price)
        
        self.house.pay(payer, getter, cost, self.ask("Date", fairshare.readdate, today()))
        self.write(f"  {self.house.name(payer)} paid {self.house.name(getter)} {pounds(cost)}.")

    def outgoings(self):
       
        totals = self.house.outgoings(self.ask("Month (YYYY-MM)", fairshare.readmonth, today()[0:7]))
        for category in totals:
            self.write("  %-12s %10s" % (category, pounds(totals[category])))
        self.write("  %-12s %10s" % ("Total", pounds(sum(totals.values()))))

    def rentday(self):
        
        self.write("  " + self.house.rentday(self.ask("Which month (YYYY-MM)", fairshare.readmonth, today()[0:7])))

    def changebills(self):
       
        for bill in self.house.bills.values():
            self.write(f"  {bill.description}: {pounds(bill.cost)} a month, paid by {self.house.name(bill.payer)}")
        
        if self.ask("1 add or change a bill, 2 remove one", lambda answer: choose(answer, ["1", "2"])) == "2":
            self.house.dropbill(self.ask("Which bill"))
        else:
            self.house.addbill(self.ask("Bill name, e.g. Rent"), self.ask("Monthly amount in £", fairshare.price),
                               self.ask("Category", str, "Bills"), self.pick("Who pays it"))
        self.write("  Done.")

    def save(self):
        fairshare.save(self.house, self.path)
        self.write(f"  Saved to {self.path}")


if __name__ == "__main__":
    house, warning = fairshare.load()
    print(warning)
    Menu(house).run()
