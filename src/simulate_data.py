import pandas as pd
import random
from datetime import datetime, timedelta
import os

OUT = os.path.join(os.path.dirname(__file__), "..", "data", "simulated_transactions.csv")

def generate_transactions(n=900, start_date="2024-01-01"):
    start = datetime.fromisoformat(start_date)
    categories = {
        "income": ["Salary", "Freelance", "Interest", "Refund"],
        "expense": ["Groceries", "Rent", "Utilities", "Shopping", "Travel", "Entertainment", "Healthcare", "Subscriptions"]
    }
    methods = ["Cash", "Card", "UPI", "NetBanking"]
    rows = []
    for i in range(n):
        date = start + timedelta(days=random.randint(0, 364))
        ttype = random.choices(["income", "expense"], weights=(0.15,0.85))[0]
        if ttype=="income":
            category = random.choice(categories["income"])
            amount = random.randint(15000, 80000)
        else:
            category = random.choice(categories["expense"])
            if category == "Rent":
                amount = random.randint(8000, 25000)
            elif category == "Groceries":
                amount = random.randint(200, 5000)
            elif category == "Subscriptions":
                amount = random.choice([199,499,149,529])
            elif category == "Travel":
                amount = random.randint(1000, 20000)
            else:
                amount = random.randint(100, 15000)
        description = f"{category} payment"
        recur = False
        interval = ""
        next_due = ""
        if category in ["Rent", "Subscriptions", "Salary"] or (random.random() < 0.05):
            recur = True
            interval = "monthly"
            next_due = (date + timedelta(days=30)).strftime("%Y-%m-%d")
        rows.append({
            "date": date.strftime("%Y-%m-%d"),
            "time": date.strftime("%H:%M:%S"),
            "amount": amount,
            "type": ttype,
            "category": category,
            "description": description,
            "payment_method": random.choice(methods),
            "tags": "",
            "recurring_flag": recur,
            "recurring_interval": interval,
            "next_due_date": next_due,
            "predicted_flag": False,
            "user_id": "user_1"
        })
    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    df.to_csv(os.path.join(os.path.dirname(__file__), "..", "data", "simulated_transactions.csv"), index=False)
    print("Saved:", OUT)
    return df

if __name__ == "__main__":
    df = generate_transactions(900)
