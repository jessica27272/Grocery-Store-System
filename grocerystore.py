import tkinter as tk
from tkinter import messagebox, ttk
import pyttsx3

# ---------- Voice setup ----------
engine = pyttsx3.init()
engine.setProperty('rate', 170)   # slightly faster, more natural
engine.setProperty('volume', 1.0) # full volume

# Set **female American English voice**
voices = engine.getProperty('voices')
selected = False
for v in voices:
    if "female" in v.name.lower() and ("us" in v.id.lower() or "america" in v.id.lower()):
        engine.setProperty('voice', v.id)
        selected = True
        break

# fallback if not found
if not selected:
    for v in voices:
        if "female" in v.name.lower():
            engine.setProperty('voice', v.id)
            break

def speak(text):
    engine.say(text)
    engine.runAndWait()

# ---------- Data ----------
products = {}
cart = {}

# ---------- Core Functions ----------
def add_product():
    pid = entry_id.get()
    name = entry_name.get()
    price = entry_price.get()
    stock = entry_stock.get()

    if pid and name and price and stock:
        try:
            price = float(price)
            stock = int(stock)
        except ValueError:
            messagebox.showerror("Error", "Price and stock must be numeric values!")
            speak("Price and stock must be numeric values")
            return

        products[pid] = {"name": name, "price": price, "stock": stock}
        refresh_table()
        messagebox.showinfo("Success", f"Product '{name}' added successfully!")
        speak(f"Product {name} added successfully")
        clear_entries()
    else:
        messagebox.showwarning("Warning", "Please fill all fields!")
        speak("Please fill all fields")

def update_product():
    pid = entry_id.get()
    if pid in products:
        name = entry_name.get() or products[pid]["name"]
        price = entry_price.get() or products[pid]["price"]
        stock = entry_stock.get() or products[pid]["stock"]

        try:
            price = float(price)
            stock = int(stock)
        except ValueError:
            messagebox.showerror("Error", "Price and stock must be numeric values!")
            speak("Price and stock must be numeric values")
            return

        products[pid] = {"name": name, "price": price, "stock": stock}
        refresh_table()
        messagebox.showinfo("Updated", f"Product '{name}' updated successfully!")
        speak(f"Product {name} updated successfully")
        clear_entries()
    else:
        messagebox.showerror("Error", "Product ID not found!")
        speak("Product ID not found")

def delete_product():
    pid = entry_id.get()
    if pid in products:
        del products[pid]
        refresh_table()
        messagebox.showinfo("Deleted", f"Product ID {pid} deleted successfully!")
        speak("Product deleted successfully")
        clear_entries()
    else:
        messagebox.showerror("Error", "Product ID not found!")
        speak("Product ID not found")

def add_to_cart():
    pid = entry_cart_id.get()
    qty = entry_cart_qty.get()

    if pid and qty:
        try:
            qty = int(qty)
        except ValueError:
            messagebox.showerror("Error", "Quantity must be a number!")
            speak("Quantity must be a number")
            return

        if pid in products:
            if qty <= products[pid]["stock"]:
                products[pid]["stock"] -= qty
                if pid in cart:
                    cart[pid]["qty"] += qty
                else:
                    cart[pid] = {"name": products[pid]["name"], "price": products[pid]["price"], "qty": qty}
                refresh_table()
                messagebox.showinfo("Added", f"Added {qty} x {products[pid]['name']} to cart.")
                speak(f"Added {qty} {products[pid]['name']} to cart")
                entry_cart_id.delete(0, tk.END)
                entry_cart_qty.delete(0, tk.END)
            else:
                messagebox.showerror("Error", "Not enough stock!")
                speak("Not enough stock")
        else:
            messagebox.showerror("Error", "Product ID not found!")
            speak("Product ID not found")
    else:
        messagebox.showwarning("Warning", "Please fill both fields!")
        speak("Please fill both fields")

def view_cart():
    if not cart:
        messagebox.showinfo("Cart", "Cart is empty!")
        speak("Your cart is empty")
        return

    cart_window = tk.Toplevel(app)
    cart_window.title("Cart")
    cart_window.geometry("450x400")
    cart_window.configure(bg="#FFDEE9")

    tk.Label(cart_window, text="Items in Cart", font=("Arial", 14, "bold"), bg="#FFDEE9").pack(pady=10)

    tree = ttk.Treeview(cart_window, columns=("Name", "Qty", "Price"), show="headings")
    tree.heading("Name", text="Name")
    tree.heading("Qty", text="Quantity")
    tree.heading("Price", text="Price (₹)")
    tree.pack(fill="both", expand=True, padx=10, pady=10)

    for pid, data in cart.items():
        tree.insert("", "end", values=(data['name'], data['qty'], f"₹{data['price'] * data['qty']}"))

    speak("Here are the items in your cart")

def generate_bill():
    if not cart:
        messagebox.showinfo("Bill", "Cart is empty!")
        speak("Your cart is empty")
        return

    total = sum(data['price'] * data['qty'] for data in cart.values())
    bill_window = tk.Toplevel(app)
    bill_window.title("Bill")
    bill_window.geometry("400x400")
    bill_window.configure(bg="#FFDEE9")

    tk.Label(bill_window, text="Your Bill", font=("Arial", 14, "bold"), bg="#FFDEE9").pack(pady=10)
    for data in cart.values():
        tk.Label(bill_window, text=f"{data['name']} x {data['qty']} = ₹{data['price'] * data['qty']}", bg="#FFDEE9").pack(anchor="w", padx=20)
    tk.Label(bill_window, text=f"Total: ₹{total}", font=("Arial", 12, "bold"), bg="#FFDEE9").pack(pady=10)
    speak(f"Your total bill is ₹{total}")

def refresh_table():
    for row in product_table.get_children():
        product_table.delete(row)
    for pid, data in products.items():
        product_table.insert("", "end", values=(pid, data["name"], data["price"], data["stock"]))

def clear_entries():
    entry_id.delete(0, tk.END)
    entry_name.delete(0, tk.END)
    entry_price.delete(0, tk.END)
    entry_stock.delete(0, tk.END)

# ---------- GUI ----------
app = tk.Tk()
app.title("Grocery Store Management")
app.geometry("950x800")
app.configure(bg="#FFDEE9")

tk.Label(app, text="🛒 GROCERY STORE SYSTEM", font=("Arial", 22, "bold"), bg="#FFDEE9").pack(pady=20)

# --- Product Frame ---
frame1 = tk.Frame(app, bg="#FFDEE9")
frame1.pack(pady=10)

tk.Label(frame1, text="Product ID:", bg="#FFDEE9").grid(row=0, column=0, padx=10, pady=5, sticky="e")
entry_id = tk.Entry(frame1)
entry_id.grid(row=0, column=1, pady=5)

tk.Label(frame1, text="Name:", bg="#FFDEE9").grid(row=1, column=0, padx=10, pady=5, sticky="e")
entry_name = tk.Entry(frame1)
entry_name.grid(row=1, column=1, pady=5)

tk.Label(frame1, text="Price (₹):", bg="#FFDEE9").grid(row=2, column=0, padx=10, pady=5, sticky="e")
entry_price = tk.Entry(frame1)
entry_price.grid(row=2, column=1, pady=5)

tk.Label(frame1, text="Stock:", bg="#FFDEE9").grid(row=3, column=0, padx=10, pady=5, sticky="e")
entry_stock = tk.Entry(frame1)
entry_stock.grid(row=3, column=1, pady=5)

tk.Button(frame1, text="Add", command=add_product, bg="#FF8FAB", fg="white", width=12).grid(row=4, column=0, pady=10)
tk.Button(frame1, text="Update", command=update_product, bg="#FF8FAB", fg="white", width=12).grid(row=4, column=1, pady=10)
tk.Button(frame1, text="Delete", command=delete_product, bg="#FF8FAB", fg="white", width=12).grid(row=4, column=2, pady=10)

# --- Product Table ---
tk.Label(app, text="Available Products", font=("Arial", 14, "bold"), bg="#FFDEE9").pack(pady=10)
product_table = ttk.Treeview(app, columns=("ID", "Name", "Price", "Stock"), show="headings")
product_table.heading("ID", text="Product ID")
product_table.heading("Name", text="Name")
product_table.heading("Price", text="Price (₹)")
product_table.heading("Stock", text="Stock")
product_table.pack(fill="x", padx=40, pady=10)

# --- Cart Section ---
frame2 = tk.Frame(app, bg="#FFDEE9")
frame2.pack(pady=15)

tk.Label(frame2, text="Product ID:", bg="#FFDEE9").grid(row=0, column=0, padx=10, pady=5, sticky="e")
entry_cart_id = tk.Entry(frame2)
entry_cart_id.grid(row=0, column=1, pady=5)

tk.Label(frame2, text="Quantity:", bg="#FFDEE9").grid(row=1, column=0, padx=10, pady=5, sticky="e")
entry_cart_qty = tk.Entry(frame2)
entry_cart_qty.grid(row=1, column=1, pady=5)

tk.Button(frame2, text="Add to Cart", command=add_to_cart, bg="#FF8FAB", fg="white", width=12).grid(row=2, column=1, pady=10)
tk.Button(frame2, text="View Cart", command=view_cart, bg="#FF8FAB", fg="white", width=12).grid(row=2, column=2, padx=10)
tk.Button(frame2, text="Generate Bill", command=generate_bill, bg="#FF8FAB", fg="white", width=12).grid(row=2, column=3, padx=10)

app.mainloop()
