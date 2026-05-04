import json, os, time
from datetime import datetime

DATA_DIR = "data"

# ================== FILE UTILS ==================

def ensure_data_dir():
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

def load_json(filename, default):
    path = os.path.join(DATA_DIR, filename)
    if not os.path.exists(path):
        save_json(filename, default)
        return default
    try:
        with open(path, "r") as f:
            return json.load(f)
    except:
        save_json(filename, default)
        return default

def save_json(filename, data):
    path = os.path.join(DATA_DIR, filename)
    with open(path, "w") as f:
        json.dump(data, f, indent=4)

def log(username, message):
    path = os.path.join(DATA_DIR, f"history_{username}.log")
    with open(path, "a") as f:
        f.write(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {message}\n")

# ================== DEFAULT DATA ==================

def init_defaults():
    users = load_json("users.json", [])
    if not users:
        users = [{
            "username": "student1",
            "password": "1234",
            "balance": 100.0,
            "failed_attempts": 0,
            "lock_until": None
        }]
        save_json("users.json", users)

    products = load_json("products.json", {})
    if not products:
        products = {
            "Geyimlər": [
                {"id": 1, "name": "T-Shirt", "price": 12.5},
                {"id": 2, "name": "Hoodie", "price": 45},
                {"id": 3, "name": "Jeans", "price": 60}
            ],
            "Elektronika": [
                {"id": 1, "name": "Qulaqlıq", "price": 35},
                {"id": 2, "name": "Powerbank", "price": 25},
                {"id": 3, "name": "Siçan", "price": 15}
            ],
            "Kitablar": [
                {"id": 1, "name": "Python Basics", "price": 30},
                {"id": 2, "name": "Clean Code", "price": 55},
                {"id": 3, "name": "Algorithms 101", "price": 20}
            ]
        }
        save_json("products.json", products)

# ================== LOGIN ==================

def login():
    users = load_json("users.json", [])

    while True:
        username = input("Username: ")
        password = input("Password: ")

        user = next((u for u in users if u["username"] == username), None)

        if not user:
            print("User not found")
            continue

        if user["lock_until"]:
            if time.time() < user["lock_until"]:
                print(f"Locked! Wait {int(user['lock_until'] - time.time())}s")
                continue
            else:
                user["failed_attempts"] = 0
                user["lock_until"] = None

        if password == user["password"]:
            print("Login success")
            log(username, "LOGIN_SUCCESS")
            save_json("users.json", users)
            return user
        else:
            print("Wrong password")
            log(username, "LOGIN_FAIL")
            user["failed_attempts"] += 1

            if user["failed_attempts"] >= 3:
                print("Cooldown 10s...")
                user["lock_until"] = time.time() + 10
                user["failed_attempts"] = 0

            save_json("users.json", users)

# ================== PRODUCTS ==================

def show_products(user):
    products = load_json("products.json", {})

    categories = list(products.keys())

    for i, cat in enumerate(categories, 1):
        print(f"{i}) {cat}")

    choice = input("Category: ")
    if not choice.isdigit():
        return

    cat = categories[int(choice)-1]
    items = products[cat]

    for p in items:
        print(f"{p['id']}) {p['name']} - {p['price']} AZN")

    pid = input("Product ID: ")
    if not pid.isdigit():
        return

    product = next((p for p in items if p["id"] == int(pid)), None)
    if not product:
        return

    qty = input("Quantity: ")
    if not qty.isdigit() or int(qty) <= 0:
        print("Invalid qty")
        return

    qty = int(qty)

    action = input("B (basket) | F (favorite) | X: ").lower()

    if action == "b":
        add_to_basket(user["username"], cat, product, qty)
    elif action == "f":
        add_to_favorites(user["username"], cat, product)

# ================== BASKET ==================

def add_to_basket(username, cat, product, qty):
    file = f"basket_{username}.json"
    basket = load_json(file, [])

    basket.append({
        "category": cat,
        "product": product["name"],
        "unit": product["price"],
        "qty": qty,
        "line_total": product["price"] * qty
    })

    save_json(file, basket)
    log(username, f"BASKET_ADD {product['name']} x{qty}")
    print("Added to basket")

def view_basket(user):
    file = f"basket_{user['username']}.json"
    basket = load_json(file, [])

    total = 0
    for i, item in enumerate(basket):
        print(f"{i}) {item['product']} x{item['qty']} = {item['line_total']}")
        total += item["line_total"]

    print("TOTAL:", total)

    cmd = input("checkout / back: ")

    if cmd == "checkout":
        checkout(user)

# ================== CHECKOUT ==================

def checkout(user):
    basket_file = f"basket_{user['username']}.json"
    basket = load_json(basket_file, [])

    total = sum(i["line_total"] for i in basket)

    if total == 0:
        print("Empty")
        return

    if user["balance"] >= total:
        user["balance"] -= total

        purchases = load_json(f"purchases_{user['username']}.json", [])
        purchases.append({
            "ts": str(datetime.now()),
            "items": basket,
            "total": total
        })

        save_json(f"purchases_{user['username']}.json", purchases)
        save_json(basket_file, [])

        users = load_json("users.json", [])
        for u in users:
            if u["username"] == user["username"]:
                u["balance"] = user["balance"]

        save_json("users.json", users)

        log(user["username"], f"CHECKOUT_SUCCESS {total}")
        print("SUCCESS")
    else:
        log(user["username"], "CHECKOUT_FAIL")
        print("Not enough balance")

# ================== FAVORITES ==================

def add_to_favorites(username, cat, product):
    file = f"favorites_{username}.json"
    favs = load_json(file, [])

    favs.append({
        "category": cat,
        "id": product["id"],
        "name": product["name"],
        "price": product["price"]
    })

    save_json(file, favs)
    log(username, f"FAVORITE_ADD {product['name']}")
    print("Added to favorites")

def view_favorites(user):
    file = f"favorites_{user['username']}.json"
    favs = load_json(file, [])

    for i, f in enumerate(favs):
        print(f"{i}) {f['name']} - {f['price']}")

# ================== HISTORY ==================

def view_history(user):
    path = os.path.join(DATA_DIR, f"history_{user['username']}.log")
    if not os.path.exists(path):
        return

    with open(path, "r") as f:
        lines = f.readlines()[-20:]

    for l in lines:
        print(l.strip())

# ================== SETTINGS ==================

def change_password(user):
    old = input("Old password: ")
    if old != user["password"]:
        print("Wrong")
        return

    new = input("New password: ")
    if len(new) < 4:
        print("Too short")
        return

    users = load_json("users.json", [])
    for u in users:
        if u["username"] == user["username"]:
            u["password"] = new

    save_json("users.json", users)
    log(user["username"], "PASSWORD_CHANGED")
    print("Updated")

# ================== MAIN ==================

def main():
    ensure_data_dir()
    init_defaults()

    user = login()

    while True:
        print("\n1) Categories")
        print("2) Basket")
        print("3) Favorites")
        print("4) History")
        print("5) Settings")
        print("6) Balance")
        print("0) Exit")

        c = input("Choice: ")

        if c == "1":
            show_products(user)
        elif c == "2":
            view_basket(user)
        elif c == "3":
            view_favorites(user)
        elif c == "4":
            view_history(user)
        elif c == "5":
            change_password(user)
        elif c == "6":
            print("Balance:", user["balance"])
        elif c == "0":
            break

if __name__ == "__main__":
    main()
