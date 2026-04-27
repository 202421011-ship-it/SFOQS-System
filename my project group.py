import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
import os


                                            #  Database 

if not os.path.exists("sfoqs.db"):
    conn = sqlite3.connect("sfoqs.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE users (
        username TEXT PRIMARY KEY,
        password TEXT,
        role TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        items TEXT,
        status TEXT,
        timestamp TEXT
    )
    """)

    cursor.execute("INSERT INTO users VALUES ('admin','1234','admin')")
    cursor.execute("INSERT INTO users VALUES ('staff','1234','staff')")
    cursor.execute("INSERT INTO users VALUES ('user','1234','customer')")
    conn.commit()
    conn.close()


                                                            # Connect DB

conn = sqlite3.connect("sfoqs.db")
cursor = conn.cursor()


                                                                 # App

root = tk.Tk()
root.title("SFOQS System")
root.geometry("1000x600")

current_user = None
current_role = None
cart = []


                                                                  # Functions


def login():
    global current_user, current_role
    u = user_entry.get()
    p = pass_entry.get()

    cursor.execute("SELECT role FROM users WHERE username=? AND password=?", (u, p))
    result = cursor.fetchone()

    if result:
        current_user = u
        current_role = result[0]
        login_frame.pack_forget()

        if current_role == "customer":
            menu_frame.pack(fill="both", expand=True)
            load_my_orders()
        else:
            dashboard_frame.pack(fill="both", expand=True)
            load_orders()
    else:
        messagebox.showerror("Error", "Invalid login")

def logout():
    menu_frame.pack_forget()
    dashboard_frame.pack_forget()
    login_frame.pack(fill="both", expand=True)


                                                      # Customer Functions


def add_item(item):
    cart.append(item)
    update_cart()

def update_cart():
    cart_box.delete(0, tk.END)
    for i in cart:
        cart_box.insert(tk.END, i)

def confirm_order():
    if not cart:
        messagebox.showwarning("Warning", "Cart is empty")
        return

    items = ", ".join(cart)
    time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute("""
    INSERT INTO orders (username, items, status, timestamp)
    VALUES (?, ?, ?, ?)
    """, (current_user, items, "Queued", time))

    conn.commit()
    order_id = cursor.lastrowid

    position = get_queue_position(order_id)

    messagebox.showinfo("Order", f"Order #{order_id}\nQueue Position: {position}")

    cart.clear()
    update_cart()
    load_my_orders()

def get_queue_position(order_id):
    cursor.execute("""
    SELECT COUNT(*) FROM orders
    WHERE id < ? AND status != 'Completed'
    """, (order_id,))
    return cursor.fetchone()[0] + 1

def load_my_orders():
    orders_box.delete(0, tk.END)
    cursor.execute("""
    SELECT id, items, status FROM orders
    WHERE username=? ORDER BY timestamp DESC
    """, (current_user,))
    for row in cursor.fetchall():
        orders_box.insert(tk.END, f"Order #{row[0]} | {row[1]} | {row[2]}")

def view_history():
    win = tk.Toplevel()
    win.title("History")
    box = tk.Listbox(win, width=80)
    box.pack()
    cursor.execute("SELECT * FROM orders WHERE username=?", (current_user,))
    for row in cursor.fetchall():
        box.insert(tk.END, row)


                                                     # Staff Dashboard


def load_orders():
    orders_list.delete(0, tk.END)
    cursor.execute("SELECT * FROM orders ORDER BY timestamp")
    for row in cursor.fetchall():
        orders_list.insert(tk.END,
            f"ID:{row[0]} | {row[1]} | {row[2]} | {row[3]}")

def update_status(status):
    selected = orders_list.get(tk.ACTIVE)
    if not selected:
        return

    order_id = int(selected.split("|")[0].replace("ID:", ""))

    cursor.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
    conn.commit()
    load_orders()


                                                            # UI


                                                           # Login
login_frame = tk.Frame(root)
tk.Label(login_frame, text="Login", font=("Arial", 20)).pack(pady=20)

user_entry = ttk.Entry(login_frame)
user_entry.pack(pady=10)

pass_entry = ttk.Entry(login_frame, show="*")
pass_entry.pack(pady=10)

ttk.Button(login_frame, text="Login", command=login).pack(pady=20)
login_frame.pack(fill="both", expand=True)

                                                    # Customer UI
menu_frame = tk.Frame(root)

                                                     # Menu
left = tk.Frame(menu_frame)
left.pack(side="left", padx=20)

tk.Label(left, text="Menu", font=("Arial", 18)).pack()
foods = ["Burger", "Pizza", "Juice", "Fries"]
for f in foods:
    ttk.Button(left, text=f, command=lambda x=f: add_item(x)).pack(pady=5)

# Cart
center = tk.Frame(menu_frame)
center.pack(side="left", padx=20)

tk.Label(center, text="Cart", font=("Arial", 18)).pack()
cart_box = tk.Listbox(center, width=25)
cart_box.pack()

ttk.Button(center, text="Confirm Order", command=confirm_order).pack(pady=5)

                                                             # Orders
right = tk.Frame(menu_frame)
right.pack(side="right", padx=20)

tk.Label(right, text="My Orders", font=("Arial", 18)).pack()
orders_box = tk.Listbox(right, width=40)
orders_box.pack()

ttk.Button(right, text="Refresh", command=load_my_orders).pack()
ttk.Button(right, text="History", command=view_history).pack()
ttk.Button(right, text="Logout", command=logout).pack()

                                                    # Dashboard
dashboard_frame = tk.Frame(root)

tk.Label(dashboard_frame, text="Dashboard", font=("Arial", 20)).pack()

orders_list = tk.Listbox(dashboard_frame, width=80)
orders_list.pack()

ttk.Button(dashboard_frame, text="Preparing",
           command=lambda: update_status("Preparing")).pack()
ttk.Button(dashboard_frame, text="Ready",
           command=lambda: update_status("Ready")).pack()
ttk.Button(dashboard_frame, text="Completed",
           command=lambda: update_status("Completed")).pack()

ttk.Button(dashboard_frame, text="Refresh", command=load_orders).pack()
ttk.Button(dashboard_frame, text="Logout", command=logout).pack()

                                              # Run
root.mainloop()