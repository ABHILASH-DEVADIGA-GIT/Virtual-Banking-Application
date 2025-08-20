#!/usr/bin/env python3
"""
Virtual Banking App - CLI
Features:
 - Register new account
 - Login with account number + PIN
 - Deposit, Withdraw, Check Balance, Transfer
 - SQLite database persistence (bank.db)
"""

import sqlite3
import os
import getpass

DB_FILE = "bank.db"

# ---------- DB Setup ----------
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS accounts (
        account_no INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        pin TEXT NOT NULL,
        balance REAL DEFAULT 0.0
    )
    """)
    conn.commit()
    conn.close()

# ---------- Core Banking Functions ----------
def register():
    name = input("Enter your name: ").strip()
    pin = getpass.getpass("Set a 4-digit PIN: ").strip()

    if not pin.isdigit() or len(pin) != 4:
        print("❌ PIN must be exactly 4 digits.")
        return

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("INSERT INTO accounts (name, pin) VALUES (?, ?)", (name, pin))
    conn.commit()
    account_no = c.lastrowid
    conn.close()
    print(f"✅ Account created successfully! Your account number is {account_no}")

def login():
    acc_no = input("Enter Account Number: ").strip()
    pin = getpass.getpass("Enter PIN: ").strip()

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM accounts WHERE account_no=? AND pin=?", (acc_no, pin))
    user = c.fetchone()
    conn.close()

    if user:
        print(f"\n🎉 Welcome, {user[1]}! Your balance is ₹{user[3]:.2f}")
        banking_menu(user[0], user[1])
    else:
        print("❌ Invalid account number or PIN.")

def deposit(acc_no):
    try:
        amt = float(input("Enter amount to deposit: "))
        if amt <= 0:
            print("❌ Invalid amount.")
            return
    except ValueError:
        print("❌ Enter a valid number.")
        return

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE accounts SET balance = balance + ? WHERE account_no=?", (amt, acc_no))
    conn.commit()
    conn.close()
    print(f"✅ Deposited ₹{amt:.2f}")

def withdraw(acc_no):
    try:
        amt = float(input("Enter amount to withdraw: "))
        if amt <= 0:
            print("❌ Invalid amount.")
            return
    except ValueError:
        print("❌ Enter a valid number.")
        return

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT balance FROM accounts WHERE account_no=?", (acc_no,))
    bal = c.fetchone()[0]

    if amt > bal:
        print("❌ Insufficient balance.")
    else:
        c.execute("UPDATE accounts SET balance = balance - ? WHERE account_no=?", (amt, acc_no))
        conn.commit()
        print(f"✅ Withdrawn ₹{amt:.2f}")
    conn.close()

def check_balance(acc_no):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT balance FROM accounts WHERE account_no=?", (acc_no,))
    bal = c.fetchone()[0]
    conn.close()
    print(f"💰 Current Balance: ₹{bal:.2f}")

def transfer(acc_no):
    to_acc = input("Enter recipient Account Number: ").strip()
    try:
        amt = float(input("Enter amount to transfer: "))
        if amt <= 0:
            print("❌ Invalid amount.")
            return
    except ValueError:
        print("❌ Enter a valid number.")
        return

    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()

    # Check sender balance
    c.execute("SELECT balance FROM accounts WHERE account_no=?", (acc_no,))
    sender_bal = c.fetchone()
    if not sender_bal or sender_bal[0] < amt:
        print("❌ Insufficient balance.")
        conn.close()
        return

    # Check recipient account
    c.execute("SELECT * FROM accounts WHERE account_no=?", (to_acc,))
    recipient = c.fetchone()
    if not recipient:
        print("❌ Recipient account not found.")
        conn.close()
        return

    # Transfer
    c.execute("UPDATE accounts SET balance = balance - ? WHERE account_no=?", (amt, acc_no))
    c.execute("UPDATE accounts SET balance = balance + ? WHERE account_no=?", (amt, to_acc))
    conn.commit()
    conn.close()
    print(f"✅ Transferred ₹{amt:.2f} to Account {to_acc}")

# ---------- Menus ----------
def banking_menu(acc_no, name):
    while True:
        print("\n--- Banking Menu ---")
        print("1. Deposit")
        print("2. Withdraw")
        print("3. Check Balance")
        print("4. Transfer")
        print("5. Logout")
        choice = input("Choose option: ")

        if choice == "1":
            deposit(acc_no)
        elif choice == "2":
            withdraw(acc_no)
        elif choice == "3":
            check_balance(acc_no)
        elif choice == "4":
            transfer(acc_no)
        elif choice == "5":
            print(f"👋 Goodbye, {name}!\n")
            break
        else:
            print("❌ Invalid choice.")

def main():
    init_db()
    while True:
        print("\n====== Virtual Banking App ======")
        print("1. Register")
        print("2. Login")
        print("3. Exit")
        choice = input("Choose option: ")

        if choice == "1":
            register()
        elif choice == "2":
            login()
        elif choice == "3":
            print("👋 Exiting. Thank you for using our bank.")
            break
        else:
            print("❌ Invalid choice.")

if __name__ == "__main__":
    main()
    