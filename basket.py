import re
import math
import json
import xml.etree.ElementTree as ET

print('''
Hello,
We lcome to our cake shop.
'''.title())

basket = []
bills = {}
bill_counter = 1


def add():
    while True:
        while True:
            item_code = input("Enter the item code: ")
            if validate_item_code(item_code):
                break
            else:
                print("Invalid item code. Only letters, numbers, and underscores are allowed.")

        item_price = get_valid_float("Enter the item price: ")
        discount = get_valid_float("Enter discount percentage: ", min_value=0.0)

        sale_price = sale_price = item_price - (item_price * discount / 100)

        quantity = get_valid_int("Enter the quantity: ")

        line_total = quantity * sale_price

        basket.append({
            "item_code": item_code,
            "internal_price": item_price,
            "discount": discount,
            "sale_price": sale_price,
            "quantity": quantity,
            "line_total": line_total
        })

        print(f"Total price of the item {item_code} is: {line_total:.2f}")

        another = input("Do you want to add another item? (y/n): ").lower()
        if another != 'y':
            break


def validate_item_code(code):
    # Accepts alphanumeric codes with optional underscores
    return re.fullmatch(r'[A-Za-z0-9_]+', code) is not None

def get_valid_float(prompt, min_value=0.0):
    while True:
        try:
            val = float(input(prompt))
            if val < min_value:
                print(f"Value must be >= {min_value}.")
            else:
                return val
        except ValueError:
            print("Invalid input. Please enter a number.")

def get_valid_int(prompt, min_value=1):
    while True:
        try:
            val = int(input(prompt))
            if val < min_value:
                print(f"Value must be >= {min_value}.")
            else:
                return val
        except ValueError:
            print("Invalid input. Please enter an integer.")

def display_basket():
    print("\nItems you added:")
    print(f"{'Line':<5}{'Item Code':<20}{'Sale Price':<12}{'Quantity':<10}{'Line Total':<12}")
    print("=" * 60)
    for index, item in enumerate(basket, 1):
        print(f"{index:<5}{item['item_code']:<20}{item['sale_price']:<12}{item['quantity']:<10}{item['line_total']:<12}")

def delete_item():
    while True:
        display_basket()
        try:
            line_number = int(input("Enter line number to delete: "))
            if 1 <= line_number <= len(basket):
                item = basket[line_number - 1]
                confirm = input(f"Are you sure you want to delete '{item['item_code']}'? (y/n): ").lower()
                if confirm == 'y':
                    del basket[line_number - 1]
                    print("Item removed.")
                else:
                    print("Deletion cancelled.")
            else:
                print("Invalid line number.")
        except ValueError:
            print("Please enter a valid number.")

        another = input("Do you want to delete another item? (y/n): ").lower()
        if another != 'y':
            break


def update_basket():
    while True:
        display_basket()
        try:
            line_number = int(input("Enter line number to update: "))
            if 1 <= line_number <= len(basket):
                item = basket[line_number - 1]
                print(f"Current values for '{item['item_code']}':")
                print(f"Sale Price: {item['sale_price']}, Discount: {item['discount']}%, Quantity: {item['quantity']}")

                # Offer the user the choice of what field to update
                print("\nWhat would you like to update?")
                print("1. Sale Price")
                print("2. Discount")
                print("3. Quantity")
                choice = input("Enter your choice (1/2/3): ")

                if choice == '1':  # Sale Price
                    new_price = get_valid_float("Enter new sale price: ")
                    item["sale_price"] = new_price
                    item["line_total"] = new_price * item["quantity"]
                    print("Sale price updated.")
                elif choice == '2':  # Discount
                    new_discount = get_valid_float("Enter new discount: ")
                    item["discount"] = new_discount
                    item["line_total"] = item["sale_price"] * item["quantity"]
                    print("Discount updated.")
                elif choice == '3':  # Quantity
                    new_quantity = get_valid_int("Enter new quantity: ")
                    item["quantity"] = new_quantity
                    item["line_total"] = item["sale_price"] * new_quantity
                    print("Quantity updated.")
                else:
                    print("Invalid choice. No updates made.")

                # Ask the user if they want to update another item
                another = input("Do you want to update another item? (y/n): ").lower()
                if another != 'y':
                    break
            else:
                print("Invalid line number.")
        except ValueError:
            print("Invalid input. Please enter a valid number.")


def generate_bill():
    global bill_counter
    if not basket:
        print("Basket is empty.")
        return
    bill_number = f"BILL{bill_counter:04d}"
    total = sum(item["line_total"] for item in basket)
    print(f"\n--- Bill {bill_number} ---")
    display_basket()
    print(f"\nGrand Total: {total}")
    bills[bill_number] = basket.copy()
    basket.clear()
    bill_counter += 1

def search_bill():
    bill_number = input("Enter the bill number: ")
    if bill_number in bills:
        print(f"\n--- Bill Details for {bill_number} ---")
        print(f"{'Item Code':<20}{'Sale Price':<12}{'Quantity':<10}{'Line Total':<12}")
        print("=" * 60)
        for item in bills[bill_number]:
            print(f"{item['item_code']:<20}{item['sale_price']:<12}{item['quantity']:<10}{item['line_total']:<12}")
    else:
        print("Bill not found.")

def calculate_checksum(line):
    upper = sum(c.isupper() for c in line)
    lower = sum(c.islower() for c in line)
    nums = sum(c.isdigit() or c == '.' for c in line)
    return upper + lower + nums


def generate_tax_file():
    format_type = input("Enter file format (csv/tsv): ").lower()
    filename = f"tax_transaction.{format_type}"
    headers = ["itemCode", "internalPrice", "discount", "salePrice", "quantity", "lineTotal", "checksum"]

    with open(filename, "w") as f:
        # Add the header row for CSV or TSV
        if format_type == 'csv':
            f.write(",".join(headers) + "\n")
        elif format_type == 'tsv':
            f.write("\t".join(headers) + "\n")
        else:
            print("Unsupported format. Only csv and tsv are supported.")
            return

        # Write transaction data
        for bill_number, items in bills.items():
            for item in items:
                line = f"{item['item_code']},{item['internal_price']},{item['discount']},{item['sale_price']},{item['quantity']},{item['line_total']}"
                checksum = calculate_checksum(line)

                # Write data with checksum at the end
                if format_type == 'csv':
                    f.write(f"{line},{checksum}\n")
                elif format_type == 'tsv':
                    f.write(f"{line.replace(',', '\t')}\t{checksum}\n")

    print(f"Tax file generated: {filename}")


def main_menu():
    while True:
        print("\n--- MENU ---")
        print("1. Add to basket")
        print("2. Delete from basket")
        print("3. Display basket")
        print("4. Update an item")
        print("5. Generate bill")
        print("6. Search bill")
        print("7. Generate tax file")
        print("8. Exit")
        choice = input("Enter your choice: ")

        if choice == '1':
            add()
        elif choice == '2':
            delete_item()
        elif choice == '3':
            display_basket()
        elif choice == '4':
            update_basket()
        elif choice == '5':
            generate_bill()
        elif choice == '6':
            search_bill()
        elif choice == '7':
            generate_tax_file()
        elif choice == '8':
            print("Thank you for using the POS system.")
            break
        else:
            print("Invalid choice. Please try again.")

main_menu()