#SMART EXPENSE TRACKER
#DAY01 - FIRST EXPENSE ENTRY

print("="*45)
print("  SMART EXPENSE TRACKER")
print("="*45)

#collect expense information

expense_name=input("Enter expense name:")
amount=float(input("Enter expense amount(Rs):"))
category=input("Enter expense category:")
description=input("Enter description:")

#Display expense summary

print("\n=========EXPENSE SUMMARY==========")

print((f"Expense :{expense_name}"))
print((f"Amount :RS.{amount:.2f}"))
print((f"Category :{category}"))
print((f"Description :{description}"))

print("="*45)
print("Expense recorder successfully!")