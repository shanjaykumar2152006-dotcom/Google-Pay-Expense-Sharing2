"""
Google Pay-Inspired Expense Sharing System
------------------------------------------
Run:
    pip install pandas numpy matplotlib
    python expense_sharing.py

The script creates demo data, calculates each member's fair share and net
balance, suggests settlements, handles refunds and missed payments, exports
CSV reports, and saves charts.

You can also copy this code into a Jupyter Notebook cell and run it.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


@dataclass
class Expense:
    expense_id: int
    description: str
    paid_by: str
    amount: float
    participants: List[str]
    weights: Optional[Dict[str, float]] = None
    kind: str = "expense"  # "expense" or "refund"


class ExpenseSharingSystem:
    def __init__(self, members: List[str]):
        cleaned = [str(m).strip() for m in members]
        if not cleaned or any(not m for m in cleaned):
            raise ValueError("Add at least one member with a non-empty name.")
        if len(set(cleaned)) != len(cleaned):
            raise ValueError("Member names must be unique.")
        self.members = cleaned
        self.expenses: List[Expense] = []
        self.payments: List[dict] = []
        self._next_id = 1

    def add_expense(
        self,
        description: str,
        paid_by: str,
        amount: float,
        participants: Optional[List[str]] = None,
        weights: Optional[Dict[str, float]] = None,
    ) -> None:
        """Record an expense. Positive amount means money spent."""
        if paid_by not in self.members:
            raise ValueError(f"Unknown payer: {paid_by}")
        amount = float(amount)
        if not np.isfinite(amount) or amount <= 0:
            raise ValueError("Expense amount must be a positive number.")

        participants = self.members.copy() if participants is None else list(participants)
        if not participants:
            raise ValueError("At least one participant is required.")
        if len(set(participants)) != len(participants):
            raise ValueError("Participants must not be repeated.")
        unknown = set(participants) - set(self.members)
        if unknown:
            raise ValueError(f"Unknown participants: {sorted(unknown)}")

        if weights is not None:
            if set(weights) != set(participants):
                raise ValueError("Provide exactly one weight for every participant.")
            weights = {m: float(w) for m, w in weights.items()}
            if any(not np.isfinite(w) or w <= 0 for w in weights.values()):
                raise ValueError("All weights must be positive numbers.")

        self.expenses.append(
            Expense(self._next_id, description.strip() or "Untitled",
                    paid_by, amount, participants, weights, "expense")
        )
        self._next_id += 1

    def add_refund(
        self,
        description: str,
        received_by: str,
        amount: float,
        participants: Optional[List[str]] = None,
        weights: Optional[Dict[str, float]] = None,
    ) -> None:
        """
        Record a refund returned to received_by.
        The refund reduces the original payer's net contribution and reduces
        the participants' expense shares in the same equal/weighted ratio.
        """
        if received_by not in self.members:
            raise ValueError(f"Unknown refund recipient: {received_by}")
        amount = float(amount)
        if not np.isfinite(amount) or amount <= 0:
            raise ValueError("Refund amount must be a positive number.")

        participants = self.members.copy() if participants is None else list(participants)
        if not participants or len(set(participants)) != len(participants):
            raise ValueError("Refund participants must be a non-empty unique list.")
        if set(participants) - set(self.members):
            raise ValueError("Refund contains an unknown participant.")
        if weights is not None:
            if set(weights) != set(participants):
                raise ValueError("Provide exactly one weight for every participant.")
            weights = {m: float(w) for m, w in weights.items()}
            if any(not np.isfinite(w) or w <= 0 for w in weights.values()):
                raise ValueError("All weights must be positive numbers.")

        self.expenses.append(
            Expense(self._next_id, description.strip() or "Refund",
                    received_by, amount, participants, weights, "refund")
        )
        self._next_id += 1

    def record_payment(self, payer: str, receiver: str, amount: float) -> None:
        """Record a settlement payment already made between two members."""
        if payer not in self.members or receiver not in self.members:
            raise ValueError("Payer and receiver must be valid members.")
        if payer == receiver:
            raise ValueError("A member cannot pay themselves.")
        amount = float(amount)
        if not np.isfinite(amount) or amount <= 0:
            raise ValueError("Payment must be a positive number.")
        self.payments.append({"payer": payer, "receiver": receiver, "amount": amount})

    def expense_table(self) -> pd.DataFrame:
        rows = []
        for e in self.expenses:
            if e.weights is None:
                total_weight = len(e.participants)
                shares = {m: e.amount / total_weight for m in e.participants}
            else:
                total_weight = sum(e.weights.values())
                shares = {m: e.amount * e.weights[m] / total_weight
                          for m in e.participants}
            for member, share in shares.items():
                rows.append({
                    "expense_id": e.expense_id,
                    "description": e.description,
                    "type": e.kind,
                    "paid_by": e.paid_by,
                    "amount": e.amount,
                    "member": member,
                    "member_share": share,
                    "split_method": "weighted" if e.weights else "equal",
                })
        return pd.DataFrame(rows)

    def balances(self) -> pd.DataFrame:
        """
        Net balance = amount paid/received - fair share - payments sent
                      + payments received.
        Positive balance: member should receive money.
        Negative balance: member should pay money.
        """
        paid = {m: 0.0 for m in self.members}
        owed_share = {m: 0.0 for m in self.members}

        for e in self.expenses:
            sign = 1 if e.kind == "expense" else -1
            paid[e.paid_by] += sign * e.amount
            if e.weights is None:
                share_map = {m: e.amount / len(e.participants)
                             for m in e.participants}
            else:
                total = sum(e.weights.values())
                share_map = {m: e.amount * e.weights[m] / total
                             for m in e.participants}
            for m, share in share_map.items():
                owed_share[m] += sign * share

        sent = {m: 0.0 for m in self.members}
        received = {m: 0.0 for m in self.members}
        for p in self.payments:
            sent[p["payer"]] += p["amount"]
            received[p["receiver"]] += p["amount"]

        rows = []
        for m in self.members:
            net = paid[m] - owed_share[m] - sent[m] + received[m]
            rows.append({
                "member": m,
                "paid_or_refunded": round(paid[m], 2),
                "fair_share": round(owed_share[m], 2),
                "payments_sent": round(sent[m], 2),
                "payments_received": round(received[m], 2),
                "net_balance": round(net, 2),
                "status": "Gets back" if net > 0.005 else
                          "Owes" if net < -0.005 else "Settled",
            })
        return pd.DataFrame(rows)

    def settlements(self) -> List[dict]:
        """Greedy settlement plan that minimises the number of transfers in practice."""
        df = self.balances()
        creditors = [[r.member, round(r.net_balance, 2)]
                     for r in df.itertuples() if r.net_balance > 0.005]
        debtors = [[r.member, round(-r.net_balance, 2)]
                   for r in df.itertuples() if r.net_balance < -0.005]
        creditors.sort(key=lambda x: x[1], reverse=True)
        debtors.sort(key=lambda x: x[1], reverse=True)

        result = []
        i = j = 0
        while i < len(debtors) and j < len(creditors):
            amount = round(min(debtors[i][1], creditors[j][1]), 2)
            if amount > 0:
                result.append({
                    "from": debtors[i][0],
                    "to": creditors[j][0],
                    "amount": amount
                })
            debtors[i][1] = round(debtors[i][1] - amount, 2)
            creditors[j][1] = round(creditors[j][1] - amount, 2)
            if debtors[i][1] <= 0.005:
                i += 1
            if creditors[j][1] <= 0.005:
                j += 1
        return result

    def show_report(self) -> None:
        print("\n========== EXPENSE SHARING REPORT ==========")
        if self.expenses:
            print("\nExpense details:")
            print(self.expense_table().to_string(index=False, formatters={
                "amount": lambda x: f"₹{x:.2f}",
                "member_share": lambda x: f"₹{x:.2f}",
            }))
        else:
            print("\nNo expenses recorded.")

        print("\nMember balances:")
        print(self.balances().to_string(index=False))

        print("\nSuggested settlements:")
        plan = self.settlements()
        if plan:
            for item in plan:
                print(f"{item['from']} pays {item['to']} ₹{item['amount']:.2f}")
        else:
            print("Everyone is settled.")

    def save_reports(self, prefix: str = "expense_sharing") -> None:
        self.expense_table().to_csv(f"{prefix}_details.csv", index=False)
        self.balances().to_csv(f"{prefix}_balances.csv", index=False)
        pd.DataFrame(self.settlements(),
                     columns=["from", "to", "amount"]).to_csv(
                         f"{prefix}_settlements.csv", index=False)
        print(f"\nCSV reports saved with prefix: {prefix}")

    def create_charts(self, prefix: str = "expense_sharing") -> None:
        if not self.expenses:
            print("Add expenses before creating charts.")
            return

        details = self.expense_table()
        totals = details.groupby("member")["member_share"].sum().reindex(
            self.members, fill_value=0)
        plt.figure(figsize=(8, 5))
        totals.plot(kind="bar")
        plt.title("Total Expense Share by Member")
        plt.xlabel("Member")
        plt.ylabel("Amount (₹)")
        plt.xticks(rotation=0)
        plt.tight_layout()
        plt.savefig(f"{prefix}_member_shares.png", dpi=150)
        plt.show()

        balances = self.balances().set_index("member")["net_balance"]
        plt.figure(figsize=(8, 5))
        balances.plot(kind="bar")
        plt.axhline(0, linewidth=1)
        plt.title("Net Balance by Member")
        plt.xlabel("Member")
        plt.ylabel("Balance (₹): positive = receives, negative = owes")
        plt.xticks(rotation=0)
        plt.tight_layout()
        plt.savefig(f"{prefix}_net_balances.png", dpi=150)
        plt.show()


def run_demo():
    # Sample group: 3 friends
    app = ExpenseSharingSystem(["Arun", "Bala", "Charan"])

    # Equal split: Arun pays ₹2,000 for all three.
    app.add_expense("Food", "Arun", 2000)

    # Equal split among Bala and Charan only.
    app.add_expense("Taxi", "Bala", 1000, participants=["Bala", "Charan"])

    # Weighted split: Arun gets weight 2, Bala 1, Charan 1.
    app.add_expense(
        "Groceries", "Charan", 800,
        participants=["Arun", "Bala", "Charan"],
        weights={"Arun": 2, "Bala": 1, "Charan": 1}
    )

    # Refund: ₹200 returned to Arun; shared among all three.
    app.add_refund("Food refund", "Arun", 200)

    app.show_report()
    app.save_reports()
    app.create_charts()


def interactive_mode():
    print("Google Pay-Inspired Expense Sharing System")
    raw = input("Enter member names separated by commas: ")
    members = [x.strip() for x in raw.split(",") if x.strip()]
    app = ExpenseSharingSystem(members)

    while True:
        print("\n1. Add equal-split expense")
        print("2. Add weighted-split expense")
        print("3. Add refund")
        print("4. Record a settlement payment")
        print("5. View report and settlement suggestions")
        print("6. Export CSV reports and charts")
        print("0. Exit")
        choice = input("Choose an option: ").strip()

        try:
            if choice in ("1", "2", "3"):
                description = input("Description: ").strip()
                payer_prompt = "Paid by / refund received by: "
                payer = input(payer_prompt).strip()
                amount = float(input("Amount in ₹: "))
                people_text = input(
                    "Participants (comma-separated; Enter for everyone): "
                ).strip()
                participants = ([x.strip() for x in people_text.split(",") if x.strip()]
                                if people_text else None)

                if choice == "1":
                    app.add_expense(description, payer, amount, participants)
                elif choice == "2":
                    if participants is None:
                        participants = app.members.copy()
                    weights = {}
                    for member in participants:
                        weights[member] = float(input(f"Weight for {member}: "))
                    app.add_expense(description, payer, amount, participants, weights)
                else:
                    app.add_refund(description, payer, amount, participants)
                print("Record added successfully.")

            elif choice == "4":
                payer = input("Who paid? ").strip()
                receiver = input("Who received the payment? ").strip()
                amount = float(input("Amount in ₹: "))
                app.record_payment(payer, receiver, amount)
                print("Payment recorded.")

            elif choice == "5":
                app.show_report()

            elif choice == "6":
                app.save_reports()
                app.create_charts()

            elif choice == "0":
                print("Thank you for using the Expense Sharing System.")
                break
            else:
                print("Invalid choice. Try again.")
        except (ValueError, KeyError) as exc:
            print(f"Input error: {exc}")


if __name__ == "__main__":
    # Set to False if you want to enter your own group and expenses.
    RUN_DEMO = True
    if RUN_DEMO:
        run_demo()
    else:
        interactive_mode()
