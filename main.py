import json
import csv
from pathlib import Path
from datetime import datetime
from collections import defaultdict

# Pandas and Matplotlib are here for the fancy number stuff 😎
try:
    import pandas as pd
except ImportError:
    pd = None

try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None


# Basic setup stuff — paths, categories and date format

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "data"
EXPORT_DIR = BASE_DIR / "exports"
CHART_DIR = BASE_DIR / "charts"

EXPENSES_FILE = DATA_DIR / "expenses.json"
BUDGETS_FILE = DATA_DIR / "budgets.json"

CATEGORIES = [
    "Food",
    "Travel",
    "Education",
    "Shopping",
    "Entertainment",
    "Health",
    "Bills",
    "Other"
]

DATE_FORMAT = "%Y-%m-%d"


# Make folders and keep our expenses safe

def initialize_project():
    """Make the folders if they are not already hanging around."""

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    EXPORT_DIR.mkdir(parents=True, exist_ok=True)
    CHART_DIR.mkdir(parents=True, exist_ok=True)

    if not EXPENSES_FILE.exists():
        save_json(EXPENSES_FILE, [])

    if not BUDGETS_FILE.exists():
        save_json(BUDGETS_FILE, {})


def save_json(file_path, data):
    """Save everything in JSON so it survives after we close the app."""

    with open(file_path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


def load_json(file_path, default):
    """Open a JSON file without the app throwing a tantrum."""

    try:
        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    except FileNotFoundError:
        return default

    except json.JSONDecodeError:
        print(f"Warning: {file_path.name} contains invalid JSON.")
        return default


def load_expenses():
    """Get all the expenses we have saved so far."""

    data = load_json(EXPENSES_FILE, [])

    if not isinstance(data, list):
        return []

    return data


def save_expenses(expenses):
    """Save the latest expense list."""

    save_json(EXPENSES_FILE, expenses)


def load_budgets():
    """Load the budgets we promised we would follow."""

    data = load_json(BUDGETS_FILE, {})

    if not isinstance(data, dict):
        return {}

    return data


def save_budgets(budgets):
    """Save the budgets for later."""

    save_json(BUDGETS_FILE, budgets)


# A little checking so nobody enters -500 rupees by mistake

def get_valid_amount(prompt):
    """No negative spending. We are tracking expenses, not earning money here."""

    while True:
        try:
            amount = float(input(prompt).strip())

            if amount <= 0:
                print("Amount must be greater than zero.")
                continue

            return round(amount, 2)

        except ValueError:
            print("Please enter a valid number.")


def get_valid_date(prompt, allow_default=True):
    """Make sure the date looks like a real date."""

    while True:
        value = input(prompt).strip()

        if not value and allow_default:
            return datetime.today().strftime(DATE_FORMAT)

        try:
            parsed_date = datetime.strptime(value, DATE_FORMAT)
            return parsed_date.strftime(DATE_FORMAT)

        except ValueError:
            print("Invalid date. Use YYYY-MM-DD format.")


def choose_category():
    """Let the user pick where the money went."""

    print("\nAvailable categories:")

    for index, category in enumerate(CATEGORIES, start=1):
        print(f"{index}. {category}")

    while True:
        choice = input("Choose category number: ").strip()

        try:
            index = int(choice)

            if 1 <= index <= len(CATEGORIES):
                return CATEGORIES[index - 1]

            print("Select a number from the displayed list.")

        except ValueError:
            print("Please enter a valid number.")


def get_next_id(expenses):
    """Give this expense its own ID so we can find it later."""

    if not expenses:
        return 1

    return max(expense["id"] for expense in expenses) + 1


# Add, see, edit or remove those expenses (RIP money)

def add_expense():
    # New expense incoming... there goes the pocket money.
    """Add another entry to the money-gone list."""

    expenses = load_expenses()

    print("\n========== ADD NEW EXPENSE ==========")

    title = input("Expense title: ").strip()

    while not title:
        print("Title cannot be empty.")
        title = input("Expense title: ").strip()

    amount = get_valid_amount("Amount (Rs): ")
    category = choose_category()

    date = get_valid_date(
        "Date (YYYY-MM-DD, press Enter for today): "
    )

    description = input("Description (optional): ").strip()

    expense = {
        "id": get_next_id(expenses),
        "title": title,
        "amount": amount,
        "category": category,
        "date": date,
        "description": description
    }

    expenses.append(expense)
    save_expenses(expenses)

    print("\nExpense added successfully!")
    print(f"Expense ID: {expense['id']}")


def display_expense(expense):
    """Show the details of one expense."""

    print("-" * 55)
    print(f"ID          : {expense['id']}")
    print(f"Title       : {expense['title']}")
    print(f"Amount      : Rs. {expense['amount']:.2f}")
    print(f"Category    : {expense['category']}")
    print(f"Date        : {expense['date']}")
    print(f"Description : {expense.get('description', '')}")


def view_expenses():
    """Show everything we have spent money on."""

    expenses = load_expenses()

    print("\n========== ALL EXPENSES ==========")

    if not expenses:
        print("No expenses recorded yet.")
        return

    for expense in sorted(
        expenses,
        key=lambda item: (item["date"], item["id"]),
        reverse=True
    ):
        display_expense(expense)

    print("-" * 55)
    print(f"Total transactions: {len(expenses)}")
    print(f"Total spending: Rs. {calculate_total(expenses):.2f}")


def find_expense(expenses, expense_id):
    """Find the expense we are looking for."""

    for expense in expenses:
        if expense["id"] == expense_id:
            return expense

    return None


def edit_expense():
    """Fix an expense if we typed something wrong."""

    expenses = load_expenses()

    if not expenses:
        print("No expenses available to edit.")
        return

    view_expenses()

    try:
        expense_id = int(input("\nEnter expense ID to edit: "))
    except ValueError:
        print("Invalid ID.")
        return

    expense = find_expense(expenses, expense_id)

    if expense is None:
        print("Expense not found.")
        return

    print("\nPress Enter to keep the existing value.")

    new_title = input(
        f"Title [{expense['title']}]: "
    ).strip()

    if new_title:
        expense["title"] = new_title

    new_amount = input(
        f"Amount [{expense['amount']}]: "
    ).strip()

    if new_amount:
        try:
            amount = float(new_amount)

            if amount <= 0:
                print("Invalid amount. Keeping the old amount.")
            else:
                expense["amount"] = round(amount, 2)

        except ValueError:
            print("Invalid amount. Keeping the old amount.")

    print("\nUpdate category?")
    print("1. Keep existing category")
    print("2. Select another category")

    if input("Choice: ").strip() == "2":
        expense["category"] = choose_category()

    new_date = input(
        f"Date [{expense['date']}] (YYYY-MM-DD): "
    ).strip()

    if new_date:
        try:
            datetime.strptime(new_date, DATE_FORMAT)
            expense["date"] = new_date
        except ValueError:
            print("Invalid date. Keeping the old date.")

    new_description = input(
        f"Description [{expense.get('description', '')}]: "
    ).strip()

    if new_description:
        expense["description"] = new_description

    save_expenses(expenses)

    print("Expense updated successfully!")


def delete_expense():
    """Remove an expense. Maybe it was added by mistake."""

    expenses = load_expenses()

    if not expenses:
        print("No expenses available to delete.")
        return

    view_expenses()

    try:
        expense_id = int(input("\nEnter expense ID to delete: "))
    except ValueError:
        print("Invalid ID.")
        return

    expense = find_expense(expenses, expense_id)

    if expense is None:
        print("Expense not found.")
        return

    display_expense(expense)

    confirmation = input(
        "\nAre you sure you want to delete this expense? (y/n): "
    ).strip().lower()

    if confirmation == "y":
        expenses.remove(expense)
        save_expenses(expenses)
        print("Expense deleted successfully.")
    else:
        print("Deletion cancelled.")


# Where we find out how much money disappeared

def calculate_total(expenses=None):
    # Time to face the damage.
    """Add up all the money that has gone bye-bye."""

    if expenses is None:
        expenses = load_expenses()

    return round(
        sum(float(expense["amount"]) for expense in expenses),
        2
    )


def calculate_average(expenses=None):
    """Find the average amount spent."""

    if expenses is None:
        expenses = load_expenses()

    if not expenses:
        return 0

    return round(
        calculate_total(expenses) / len(expenses),
        2
    )


def highest_expense(expenses=None):
    """Find the most expensive entry."""

    if expenses is None:
        expenses = load_expenses()

    if not expenses:
        return None

    return max(expenses, key=lambda item: item["amount"])


def show_statistics():
    """Show the big picture of our spending."""

    expenses = load_expenses()

    if not expenses:
        print("No data available.")
        return

    highest = highest_expense(expenses)

    print("\n========== EXPENSE STATISTICS ==========")
    print(f"Total transactions : {len(expenses)}")
    print(f"Total spending     : Rs. {calculate_total(expenses):.2f}")
    print(f"Average expense    : Rs. {calculate_average(expenses):.2f}")
    print(
        f"Highest expense    : Rs. {highest['amount']:.2f}"
        f" ({highest['title']})"
    )


def category_report():
    """See which category is eating up the budget."""

    expenses = load_expenses()

    if not expenses:
        print("No expenses available.")
        return

    totals = defaultdict(float)
    counts = defaultdict(int)

    for expense in expenses:
        category = expense["category"]
        totals[category] += float(expense["amount"])
        counts[category] += 1

    print("\n========== CATEGORY-WISE REPORT ==========")

    for category in sorted(totals):
        print(
            f"{category:18} "
            f"Rs. {totals[category]:10.2f} "
            f"({counts[category]} transactions)"
        )


def monthly_report():
    """Show what happened to the money in one month."""

    expenses = load_expenses()

    if not expenses:
        print("No expenses available.")
        return

    month = input(
        "Enter month (YYYY-MM): "
    ).strip()

    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Invalid month. Use YYYY-MM.")
        return

    monthly_expenses = [
        expense for expense in expenses
        if expense["date"].startswith(month)
    ]

    if not monthly_expenses:
        print(f"No expenses found for {month}.")
        return

    print(f"\n========== REPORT FOR {month} ==========")

    for expense in monthly_expenses:
        print(
            f"{expense['date']} | "
            f"{expense['title']} | "
            f"{expense['category']} | "
            f"Rs. {expense['amount']:.2f}"
        )

    print("-" * 55)
    print(f"Transactions : {len(monthly_expenses)}")
    print(f"Total        : Rs. {calculate_total(monthly_expenses):.2f}")
    print(f"Average      : Rs. {calculate_average(monthly_expenses):.2f}")


def search_expenses():
    """Search for a particular expense or category."""

    expenses = load_expenses()

    if not expenses:
        print("No expenses available.")
        return

    keyword = input(
        "Search by title or category: "
    ).strip().lower()

    if not keyword:
        print("Search term cannot be empty.")
        return

    results = [
        expense for expense in expenses
        if keyword in expense["title"].lower()
        or keyword in expense["category"].lower()
    ]

    print(f"\nFound {len(results)} matching expense(s).")

    for expense in results:
        display_expense(expense)


def filter_expenses():
    """Find the expensive stuff."""

    expenses = load_expenses()

    if not expenses:
        print("No expenses available.")
        return

    minimum = get_valid_amount("Show expenses above Rs: ")

    results = [
        expense for expense in expenses
        if expense["amount"] > minimum
    ]

    print(f"\nExpenses above Rs. {minimum:.2f}:")

    if not results:
        print("No matching expenses.")
        return

    for expense in results:
        display_expense(expense)


# Budget time. Future us will hopefully behave.

def set_monthly_budget():
    """Set a limit before the wallet starts crying."""

    budgets = load_budgets()

    month = input("Enter budget month (YYYY-MM): ").strip()

    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Invalid month. Use YYYY-MM.")
        return

    amount = get_valid_amount("Enter monthly budget (Rs): ")

    budgets[month] = amount
    save_budgets(budgets)

    print(f"Budget for {month} saved successfully.")


def check_budget():
    """Check whether we behaved or crossed the budget."""

    budgets = load_budgets()
    expenses = load_expenses()

    month = input("Enter month (YYYY-MM): ").strip()

    try:
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        print("Invalid month. Use YYYY-MM.")
        return

    if month not in budgets:
        print("No budget has been set for this month.")
        return

    spent = calculate_total([
        expense for expense in expenses
        if expense["date"].startswith(month)
    ])

    budget = float(budgets[month])
    remaining = budget - spent

    print(f"\n========== BUDGET REPORT: {month} ==========")
    print(f"Monthly budget : Rs. {budget:.2f}")
    print(f"Total spent    : Rs. {spent:.2f}")
    print(f"Remaining      : Rs. {remaining:.2f}")

    if spent > budget:
        print("WARNING: You have exceeded your budget!")
    elif spent == budget:
        print("You have used your entire budget.")
    else:
        print("You are within your budget.")


# Take the data outside in a CSV file

def export_to_csv():
    """Save the expense list as a spreadsheet-friendly CSV."""

    expenses = load_expenses()

    if not expenses:
        print("No expenses available to export.")
        return

    filename = (
        f"expenses_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    )

    file_path = EXPORT_DIR / filename

    fieldnames = [
        "id",
        "title",
        "amount",
        "category",
        "date",
        "description"
    ]

    with open(
        file_path,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        for expense in expenses:
            writer.writerow({
                field: expense.get(field, "")
                for field in fieldnames
            })

    print(f"CSV exported successfully: {file_path}")


# Pretty charts because plain numbers are boring

def analyze_with_pandas():
    """Let Pandas do some number crunching."""

    if pd is None:
        print("Pandas is not installed. Run: pip install pandas")
        return

    expenses = load_expenses()

    if not expenses:
        print("No expenses available.")
        return

    df = pd.DataFrame(expenses)

    df["amount"] = pd.to_numeric(df["amount"])
    df["date"] = pd.to_datetime(df["date"])

    print("\n========== PANDAS DATA ANALYSIS ==========")

    print("\nExpense dataset:")
    print(df.to_string(index=False))

    print("\nCategory-wise spending:")
    print(
        df.groupby("category")["amount"]
        .agg(["sum", "mean", "count"])
        .round(2)
    )

    print("\nMonthly spending:")
    print(
        df.groupby(df["date"].dt.to_period("M"))["amount"]
        .sum()
        .round(2)
    )


def generate_charts():
    # Turning spending into colourful evidence.
    if pd is None or plt is None:
        print(
            "Chart dependencies missing. "
            "Install them using: pip install pandas matplotlib"
        )
        return

    expenses = load_expenses()

    if not expenses:
        print("No expenses available to visualize.")
        return

    df = pd.DataFrame(expenses)

    df["amount"] = pd.to_numeric(df["amount"])
    df["date"] = pd.to_datetime(df["date"])

    # Category-wise chart
    category_data = df.groupby("category")["amount"].sum()

    plt.figure(figsize=(9, 5))
    category_data.plot(kind="bar")
    plt.title("Category-wise Expense Distribution")
    plt.xlabel("Category")
    plt.ylabel("Amount (Rs)")
    plt.xticks(rotation=30)
    plt.tight_layout()

    category_path = CHART_DIR / "category_expenses.png"
    plt.savefig(category_path)
    plt.close()

    # Monthly chart
    monthly_data = (
        df.groupby(df["date"].dt.to_period("M"))["amount"]
        .sum()
    )

    plt.figure(figsize=(9, 5))
    monthly_data.plot(kind="line", marker="o")
    plt.title("Monthly Expense Trend")
    plt.xlabel("Month")
    plt.ylabel("Amount (Rs)")
    plt.grid(True)
    plt.tight_layout()

    monthly_path = CHART_DIR / "monthly_expenses.png"
    plt.savefig(monthly_path)
    plt.close()

    print("\nCharts generated successfully!")
    print(f"Category chart: {category_path}")
    print(f"Monthly chart : {monthly_path}")


# The main menu — choose your adventure

def display_menu():
    """Show the options. Pick one and let us get going."""

    print("\n")
    print("=" * 55)
    print("             SMART EXPENSE TRACKER")
    print("=" * 55)

    print("1.  Add Expense")
    print("2.  View All Expenses")
    print("3.  Edit Expense")
    print("4.  Delete Expense")
    print("5.  Expense Statistics")
    print("6.  Category-wise Report")
    print("7.  Monthly Report")
    print("8.  Search Expenses")
    print("9.  Filter Expenses")
    print("10. Set Monthly Budget")
    print("11. Check Monthly Budget")
    print("12. Export Expenses to CSV")
    print("13. Pandas Data Analysis")
    print("14. Generate Charts")
    print("15. Exit")

    print("=" * 55)


def main():
    # The app lives here. It only goes home when we choose Exit.
    """Start the tracker and keep showing the menu until we leave."""

    initialize_project()

    print("\nWelcome to Smart Expense Tracker!")

    while True:
        display_menu()

        choice = input("Enter your choice (1-15): ").strip()

        if choice == "1":
            add_expense()

        elif choice == "2":
            view_expenses()

        elif choice == "3":
            edit_expense()

        elif choice == "4":
            delete_expense()

        elif choice == "5":
            show_statistics()

        elif choice == "6":
            category_report()

        elif choice == "7":
            monthly_report()

        elif choice == "8":
            search_expenses()

        elif choice == "9":
            filter_expenses()

        elif choice == "10":
            set_monthly_budget()

        elif choice == "11":
            check_budget()

        elif choice == "12":
            export_to_csv()

        elif choice == "13":
            analyze_with_pandas()

        elif choice == "14":
            generate_charts()

        elif choice == "15":
            print("\nThank you for using Smart Expense Tracker!")
            print("Your expenses have been saved.")
            break

        else:
            print("Invalid choice. Please select 1-15.")


if __name__ == "__main__":
    main()
