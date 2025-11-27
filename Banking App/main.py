from pywebio.input import input, actions, input_group
from pywebio.output import *
from pywebio.session import set_env, run_js, hold


users = {
    "admin": {
        "password": "admin123",
        "balance": 1000,
        "transactions": [("Car Insurance", 100), ("Rent", 500)],
        "payees": ["Gina", "Josh"]
    },
    "Josh": {
        "password": "Josh123",
        "balance": 750,
        "transactions": [("Fuel", 45), ("Snacks", 20)],
        "payees": ["Gina"]
    },
    "Gina": {
        "password": "Gina123",
        "balance": 2300,
        "transactions": [("Clothes", 150), ("Gym", 30)],
        "payees": ["Josh"]
    }
}

session = {'logged_in': False, 'user': None}


def login():
    clear()
    put_html("<h2>🔐 Login</h2>")
    creds = input_group("Login", [
        input("Username", name="username"),
        input("Password", type="password", name="password")
    ])
    u, p = creds['username'], creds['password']
    if u in users and users[u]['password'] == p:
        session.update({'logged_in': True, 'user': u})
        toast("✅ Logged in!")
        accounts_page()
    else:
        toast("❌ Invalid credentials", color="error")
        home()


def reset_password():
    clear()
    new_pass = input_group("Reset Password", [
        input("New Password", type="password", name="pass1"),
        input("Confirm Password", type="password", name="pass2")
    ])
    if new_pass['pass1'] == new_pass['pass2']:
        toast("✅ Password updated (simulated)")
        home()
    else:
        toast("❌ Passwords do not match", color="error")
        reset_password()


def accounts_page():
    clear()
    user = session['user']
    put_html(f"<h2>🏦 Accounts for {user}</h2>")
    put_markdown(f"**Balance:** £{users[user]['balance']}")
    put_buttons(["Account Summary", "Products", "Logout"], onclick=lambda b: route(b))


def account_summary():
    clear()
    user = session['user']
    put_html("<h2>📊 Account Summary</h2>")
    put_text(f"Balance: £{users[user]['balance']}")
    put_html("<h3>Transactions</h3>")
    for desc, amt in users[user]['transactions']:
        put_text(f"{desc} - £{amt}")
    put_buttons(["Move Money", "🏠 Home", "Logout"], onclick=lambda b: route(b))


def move_money():
    clear()
    user = session['user']
    payees = users[user].get('payees', [])
    session['selected_payee'] = None
    choice = actions("Select Payee", buttons=payees + ["➕ Add New Payee", "🏠 Home"])
    if choice == "➕ Add New Payee":
        add_payee()
    elif choice == "🏠 Home":
        accounts_page()
    else:
        session['selected_payee'] = choice
        session['amount'] = input(f"Enter amount to pay {choice} (£):", type="number")
        put_buttons(["Submit", "Cancel"], onclick=lambda b: payment_complete(b))


def payment_complete(btn):
    clear()
    user = session['user']
    payee = session.get('selected_payee')
    amount = session.get('amount')

    if btn == "Submit":
        amount = float(amount)
        if users[user]['balance'] < amount:
            toast("❌ Insufficient funds!", color="error")
            move_money()
            return
        users[user]['balance'] -= amount
        users[user]['transactions'].insert(0, (f"Payment to {payee}", amount))
        if payee in users:
            users[payee]['balance'] += amount
            users[payee]['transactions'].insert(0, (f"Payment from {user}", amount))
        put_html("<h2>✅ PAYMENT SUCCESS</h2>")
        put_buttons(["Back to Payees", "🏠 Home"], onclick=lambda b: move_money() if b == "Back to Payees" else accounts_page())
    else:
        move_money()


def add_payee():
    clear()
    new_payee = input_group("Add New Payee", [
        input("Name", name="name"),
        input("Bank", name="bank"),
        input("Account Number", name="acc"),
        input("Sort Code", name="sort")
    ])
    users[session['user']]['payees'].append(new_payee['name'])
    put_html("<h3>✅ NEW PAYEE ADDED</h3>")
    put_buttons(["Back to Payees", "🏠 Home"], onclick=lambda b: move_money() if b == "Back to Payees" else accounts_page())


def products_page():
    clear()
    put_html("<h2>💼 Products</h2>")
    put_buttons(["Loans", "🏠 Home", "Logout"], onclick=lambda b: route(b))


def loans_page():
    clear()
    put_html("<h2>📄 Loan Offers</h2>")
    user = session['user']
    balance = users[user]['balance']
    put_text(f"Hi {user}, based on your balance of £{balance}, here are your loan options:")

    if balance < 1000:
        loans = [(500, 9, 6), (1000, 11, 12)]
    elif balance < 3000:
        loans = [(2000, 8, 12), (5000, 10, 24)]
    else:
        loans = [(10000, 5, 36), (25000, 6, 60)]

    for amt, rate, term in loans:
        put_markdown(f"**Loan:** £{amt} | **Rate:** {rate}% APR | **Term:** {term} months")
        put_buttons([f"Apply for £{amt}"], onclick=lambda b, a=amt, r=rate, t=term: loan_application(a, r, t))

    put_buttons(["Back to Products", "🏠 Home", "Logout"], onclick=lambda b: route(b))


def loan_application(amount, rate, term):
    clear()
    user = session['user']
    interest = amount * ((1 + (rate / 100)) ** (term / 12)) - amount
    total = amount + interest
    users[user]['balance'] += amount
    users[user]['transactions'].insert(0, (f"Loan credited: £{amount}", amount))

    put_html("<h2>✅ LOAN APPROVED</h2>")
    put_text(f"Loan Amount: £{amount}")
    put_text(f"Interest: £{interest:.2f}")
    put_text(f"Total to repay over {term} months: £{total:.2f}")
    put_buttons(["Back to Loans", "🏠 Home"], onclick=lambda b: loans_page() if b == "Back to Loans" else accounts_page())


def home():
    clear()
    put_html("<h1> Welcome to Your Banking App</h1>")
    put_buttons(["🔐 Login", "Reset Password"], onclick=lambda b: route(b))


def logout():
    session.update({'logged_in': False, 'user': None})
    toast("👋 Logged out!")
    home()


def route(btn):
    if btn == "🔐 Login":
        login()
    elif btn == "Reset Password":
        reset_password()
    elif btn == "Account Summary":
        account_summary()
    elif btn == "Move Money":
        move_money()
    elif btn == "Products":
        products_page()
    elif btn == "Loans":
        loans_page()
    elif btn == "🏠 Home":
        accounts_page()
    elif btn == "Logout":
        logout()


def main():
    set_env(title="Banking App")
    home()
    hold()


if __name__ == '__main__':
    from pywebio.platform.tornado_http import start_server
    start_server(main, port=8080, debug=True)
