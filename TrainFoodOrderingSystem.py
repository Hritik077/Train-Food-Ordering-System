import tkinter as tk
from tkinter import ttk, messagebox
from typing import List
from datetime import datetime
import sqlite3
import hashlib

# Classes
class User:
    def __init__(self, username: str, password: str, name: str = "", contact: str = ""):
        self.username = username
        self.password = password
        self.name = name
        self.contact = contact
        self.order_history: List['Order'] = []

class MenuItem:
    def __init__(self, name: str, price: float, category: str, is_veg: bool):
        self.name = name
        self.price = price
        self.category = category
        self.is_veg = is_veg

class Order:
    def __init__(self, username: str):
        self.items: List[MenuItem] = []
        self.status = "Pending"
        self.total = 0.0
        self.order_time = datetime.now()
        self.username = username
        self.pnr_number = ""
        self.order_id = f"{username}-{datetime.now().strftime('%Y%m%d%H%M%S')}"

    def add_item(self, item: MenuItem):
        self.items.append(item)
        self.total += item.price

    def clear(self):
        self.items.clear()
        self.total = 0.0

class CustomStyle:
    PRIMARY_COLOR = "#1a73e8"
    SECONDARY_COLOR = "#4285f4"
    BG_COLOR = "#f8f9fa"
    ACCENT_COLOR = "#fbbc05"
    TEXT_COLOR = "#202124"
    WHITE = "#ffffff"
    LARGE_FONT = ("Helvetica", 24, "bold")
    MEDIUM_FONT = ("Helvetica", 16)
    SMALL_FONT = ("Helvetica", 12)
    BUTTON_FONT = ("Helvetica", 12, "bold")

# Helper function to hash passwords
def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

# Database functions
def create_database():
    conn = sqlite3.connect('food_ordering_system.db')
    cursor = conn.cursor()

    # Users Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            contact TEXT,
            username TEXT UNIQUE,
            password TEXT
        )
    ''')

    # Menu Items Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS menu_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price REAL,
            category TEXT,
            is_veg BOOLEAN
        )
    ''')

    # Orders Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT,
            pnr_number TEXT,
            status TEXT,
            total REAL
        )
    ''')

    # Add sample admin user
    cursor.execute('SELECT COUNT(*) FROM users WHERE username = ?', ("admin",))
    if cursor.fetchone()[0] == 0:
        hashed_password = hash_password("admin123")
        cursor.execute('INSERT INTO users (name, contact, username, password) VALUES (?, ?, ?, ?)', 
                       ("Admin", "1234567890", "admin", hashed_password))

    # Add sample menu items
    sample_items = [
        # Veg Items
        ("Veg Biryani", 150.0, "Veg", True),
        ("Paneer Tikka", 200.0, "Veg", True),
        # Non-Veg Items
        ("Chicken Biryani", 250.0, "Non-Veg", False),
        ("Butter Chicken", 300.0, "Non-Veg", False),
        # Beverages
        ("Masala Chai", 50.0, "Beverage", True),
        ("Cold Coffee", 80.0, "Beverage", True),
        ("Fresh Lime Soda", 60.0, "Beverage", True),
        ("Mango Lassi", 70.0, "Beverage", True),
        ("Green Tea", 40.0, "Beverage", True),
        ("Orange Juice", 90.0, "Beverage", True),
        ("Mineral Water", 20.0, "Beverage", True),
        ("Coke", 40.0, "Beverage", True),
        ("Pepsi", 40.0, "Beverage", True),
        ("Lemonade", 60.0, "Beverage", True),
    ]

    # Always insert sample items to ensure all categories are populated
    cursor.executemany('INSERT OR IGNORE INTO menu_items (name, price, category, is_veg) VALUES (?, ?, ?, ?)', sample_items)

    conn.commit()
    conn.close()

def register_user(name, contact, username, password):
    conn = sqlite3.connect('food_ordering_system.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
    if cursor.fetchone():
        conn.close()
        return False
    hashed_password = hash_password(password)
    cursor.execute('INSERT INTO users (name, contact, username, password) VALUES (?, ?, ?, ?)', 
                   (name, contact, username, hashed_password))
    conn.commit()
    conn.close()
    return True

def authenticate_user(username, password):
    conn = sqlite3.connect('food_ordering_system.db')
    cursor = conn.cursor()
    cursor.execute('SELECT password, name, contact FROM users WHERE username = ?', (username,))
    user = cursor.fetchone()
    conn.close()
    if user and hash_password(password) == user[0]:
        return user[1], user[2]  # Return name and contact
    return None, None

def fetch_menu_items(category):
    conn = sqlite3.connect('food_ordering_system.db')
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM menu_items WHERE category = ?', (category,))
    menu_items = cursor.fetchall()
    conn.close()
    return [MenuItem(item[1], item[2], item[3], item[4]) for item in menu_items]

def save_order(order):
    conn = sqlite3.connect('food_ordering_system.db')
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO orders (username, pnr_number, status, total)
        VALUES (?, ?, ?, ?)
    ''', (order.username, order.pnr_number, order.status, order.total))
    conn.commit()
    conn.close()

# Main Application
class FoodOrderingSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Train Food Ordering System")
        self.root.geometry("1200x800")
        self.root.configure(bg=CustomStyle.BG_COLOR)
        self.style = ttk.Style()
        self.style.configure("Custom.TFrame", background=CustomStyle.BG_COLOR)
        self.style.configure("Custom.TLabel", background=CustomStyle.BG_COLOR, foreground=CustomStyle.TEXT_COLOR, font=CustomStyle.MEDIUM_FONT)
        self.style.configure("Title.TLabel", background=CustomStyle.BG_COLOR, foreground=CustomStyle.PRIMARY_COLOR, font=CustomStyle.LARGE_FONT)
        self.style.configure("Custom.TButton", font=CustomStyle.BUTTON_FONT, padding=10)
        self.current_user = None
        self.current_order = None
        create_database()
        self.setup_login_ui()

    def create_custom_entry(self, parent, width=20):
        entry = ttk.Entry(parent, width=width, font=CustomStyle.MEDIUM_FONT)
        entry.configure(style="Custom.TEntry")
        return entry

    def setup_login_ui(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        main_container = ttk.Frame(self.root, style="Custom.TFrame")
        main_container.place(relx=0.5, rely=0.5, anchor=tk.CENTER)
        welcome_frame = ttk.Frame(main_container, style="Custom.TFrame")
        welcome_frame.pack(pady=20)
        welcome_label = ttk.Label(welcome_frame, text="Welcome to Train Food Express", style="Title.TLabel")
        welcome_label.pack()
        subtitle_label = ttk.Label(welcome_frame, text="Order delicious meals straight to your seat!", style="Custom.TLabel")
        subtitle_label.pack(pady=10)
        login_frame = ttk.Frame(main_container, style="Custom.TFrame")
        login_frame.pack(pady=20, padx=40)
        ttk.Label(login_frame, text="Username:", style="Custom.TLabel").grid(row=0, column=0, sticky=tk.W, pady=10)
        self.username_var = tk.StringVar()
        username_entry = self.create_custom_entry(login_frame)
        username_entry.grid(row=0, column=1, pady=10, padx=10)
        username_entry.config(textvariable=self.username_var)
        ttk.Label(login_frame, text="Password:", style="Custom.TLabel").grid(row=1, column=0, sticky=tk.W, pady=10)
        self.password_var = tk.StringVar()
        password_entry = self.create_custom_entry(login_frame)
        password_entry.configure(show="*")
        password_entry.grid(row=1, column=1, pady=10, padx=10)
        password_entry.config(textvariable=self.password_var)
        button_frame = ttk.Frame(main_container, style="Custom.TFrame")
        button_frame.pack(pady=20)
        login_button = tk.Button(button_frame, text="Login", command=self.login, bg=CustomStyle.PRIMARY_COLOR, fg=CustomStyle.WHITE, font=CustomStyle.BUTTON_FONT, padx=30, pady=10, relief=tk.FLAT, cursor="hand2")
        login_button.pack(side=tk.LEFT, padx=10)
        register_button = tk.Button(button_frame, text="Register", command=self.register, bg=CustomStyle.SECONDARY_COLOR, fg=CustomStyle.WHITE, font=CustomStyle.BUTTON_FONT, padx=30, pady=10, relief=tk.FLAT, cursor="hand2")
        register_button.pack(side=tk.LEFT, padx=10)

    def register(self):
        registration_window = tk.Toplevel(self.root)
        registration_window.title("Register")
        registration_window.geometry("400x400")
        registration_window.configure(bg=CustomStyle.BG_COLOR)
        ttk.Label(registration_window, text="Name:", style="Custom.TLabel").grid(row=0, column=0, sticky=tk.W, pady=10)
        name_var = tk.StringVar()
        ttk.Entry(registration_window, textvariable=name_var, font=CustomStyle.MEDIUM_FONT).grid(row=0, column=1, pady=10, padx=10)
        ttk.Label(registration_window, text="Contact:", style="Custom.TLabel").grid(row=1, column=0, sticky=tk.W, pady=10)
        contact_var = tk.StringVar()
        ttk.Entry(registration_window, textvariable=contact_var, font=CustomStyle.MEDIUM_FONT).grid(row=1, column=1, pady=10, padx=10)
        ttk.Label(registration_window, text="Username:", style="Custom.TLabel").grid(row=2, column=0, sticky=tk.W, pady=10)
        username_var = tk.StringVar()
        ttk.Entry(registration_window, textvariable=username_var, font=CustomStyle.MEDIUM_FONT).grid(row=2, column=1, pady=10, padx=10)
        ttk.Label(registration_window, text="Password:", style="Custom.TLabel").grid(row=3, column=0, sticky=tk.W, pady=10)
        password_var = tk.StringVar()
        password_entry = ttk.Entry(registration_window, textvariable=password_var, show="*", font=CustomStyle.MEDIUM_FONT)
        password_entry.grid(row=3, column=1, pady=10, padx=10)

        def submit_registration():
            name = name_var.get().strip()
            contact = contact_var.get().strip()
            username = username_var.get().strip()
            password = password_var.get().strip()
            if not all([name, contact, username, password]):
                messagebox.showerror("Error", "All fields are required")
                return
            if not name.isalpha():
                messagebox.showerror("Error", "Name must contain only alphabets")
                return
            if not contact.isdigit() or len(contact) != 10:
                messagebox.showerror("Error", "Contact must be a 10-digit number")
                return
            if not register_user(name, contact, username, password):
                messagebox.showerror("Error", "Username already exists")
                return
            messagebox.showinfo("Success", "Registration successful! Please login.")
            registration_window.destroy()

        submit_button = tk.Button(registration_window, text="Submit", command=submit_registration, bg=CustomStyle.PRIMARY_COLOR, fg=CustomStyle.WHITE, font=CustomStyle.BUTTON_FONT)
        submit_button.grid(row=4, column=0, columnspan=2, pady=20)

    def login(self):
        username = self.username_var.get().strip()
        password = self.password_var.get().strip()
        name, contact = authenticate_user(username, password)
        if name and contact:
            self.current_user = User(username, password, name, contact)
            self.setup_main_ui()
        else:
            messagebox.showerror("Error", "Invalid username or password")

    def setup_main_ui(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        main_container = ttk.Frame(self.root, style="Custom.TFrame")
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        welcome_banner = tk.Frame(main_container, bg=CustomStyle.PRIMARY_COLOR)
        welcome_banner.pack(fill=tk.X, pady=(0, 20))
        welcome_text = f"Welcome aboard, {self.current_user.name}!"
        tk.Label(welcome_banner, text=welcome_text, font=CustomStyle.LARGE_FONT, bg=CustomStyle.PRIMARY_COLOR, fg=CustomStyle.WHITE).pack(pady=20)
        content_frame = ttk.Frame(main_container, style="Custom.TFrame")
        content_frame.pack(fill=tk.BOTH, expand=True)
        menu_frame = ttk.LabelFrame(content_frame, text="Menu", style="Custom.TFrame", padding=20)
        menu_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
        category_frame = ttk.Frame(menu_frame, style="Custom.TFrame")
        category_frame.pack(fill=tk.X)
        veg_button = tk.Button(category_frame, text="Veg", command=lambda: self.update_menu_items("Veg"), bg=CustomStyle.SECONDARY_COLOR, fg=CustomStyle.WHITE, font=CustomStyle.BUTTON_FONT)
        veg_button.pack(side=tk.LEFT, padx=10)
        non_veg_button = tk.Button(category_frame, text="Non-Veg", command=lambda: self.update_menu_items("Non-Veg"), bg=CustomStyle.SECONDARY_COLOR, fg=CustomStyle.WHITE, font=CustomStyle.BUTTON_FONT)
        non_veg_button.pack(side=tk.LEFT, padx=10)
        beverage_button = tk.Button(category_frame, text="Beverage", command=lambda: self.update_menu_items("Beverage"), bg=CustomStyle.SECONDARY_COLOR, fg=CustomStyle.WHITE, font=CustomStyle.BUTTON_FONT)
        beverage_button.pack(side=tk.LEFT, padx=10)
        self.menu_listbox = tk.Listbox(menu_frame, font=CustomStyle.MEDIUM_FONT)
        self.menu_listbox.pack(fill=tk.BOTH, expand=True)
        add_to_cart_button = tk.Button(menu_frame, text="Add to Cart", command=self.add_to_cart, bg=CustomStyle.PRIMARY_COLOR, fg=CustomStyle.WHITE, font=CustomStyle.BUTTON_FONT)
        add_to_cart_button.pack(pady=10)
        action_buttons_frame = ttk.Frame(content_frame, style="Custom.TFrame")
        action_buttons_frame.pack(side=tk.LEFT, padx=10, pady=20)
        view_cart_button = tk.Button(action_buttons_frame, text="View Cart", command=self.view_cart, bg=CustomStyle.SECONDARY_COLOR, fg=CustomStyle.WHITE, font=CustomStyle.BUTTON_FONT)
        view_cart_button.pack(pady=10)
        make_payment_button = tk.Button(action_buttons_frame, text="Make Payment", command=self.make_payment, bg=CustomStyle.PRIMARY_COLOR, fg=CustomStyle.WHITE, font=CustomStyle.BUTTON_FONT)
        make_payment_button.pack(pady=10)
        cancel_order_button = tk.Button(action_buttons_frame, text="Cancel Order", command=self.cancel_order, bg=CustomStyle.ACCENT_COLOR, fg=CustomStyle.WHITE, font=CustomStyle.BUTTON_FONT)
        cancel_order_button.pack(pady=10)
        track_order_button = tk.Button(action_buttons_frame, text="Track Order", command=self.track_order, bg=CustomStyle.SECONDARY_COLOR, fg=CustomStyle.WHITE, font=CustomStyle.BUTTON_FONT)
        track_order_button.pack(pady=10)
        logout_button = tk.Button(action_buttons_frame, text="Logout", command=self.logout, bg=CustomStyle.SECONDARY_COLOR, fg=CustomStyle.WHITE, font=CustomStyle.BUTTON_FONT)
        logout_button.pack(pady=10)
        self.update_menu_items("Veg")

    def update_menu_items(self, category):
        self.menu_listbox.delete(0, tk.END)
        menu_items = fetch_menu_items(category)
        print(f"Category: {category}, Items: {len(menu_items)}")  # Debugging line
        for item in menu_items:
            display_name = f"{item.name} - ₹{item.price:.2f}"
            self.menu_listbox.insert(tk.END, display_name)

    def add_to_cart(self):
        if not self.current_user:
            messagebox.showerror("Error", "Please login first")
            return
        selected_item_index = self.menu_listbox.curselection()
        if not selected_item_index:
            messagebox.showerror("Error", "Please select a menu item")
            return
        selected_item_name = self.menu_listbox.get(selected_item_index[0]).split(" - ")[0]
        menu_items = fetch_menu_items("Veg") + fetch_menu_items("Non-Veg") + fetch_menu_items("Beverage")
        selected_item = next((item for item in menu_items if item.name == selected_item_name), None)
        if not selected_item:
            messagebox.showerror("Error", "Selected item not found")
            return
        if not self.current_order:
            self.current_order = Order(self.current_user.username)
        self.current_order.add_item(selected_item)
        messagebox.showinfo("Success", f"{selected_item.name} added to your cart.")

    def view_cart(self):
        if not self.current_order or not self.current_order.items:
            messagebox.showinfo("Cart", "Your cart is empty.")
            return
        cart_message = "Your Cart:\n"
        for item in self.current_order.items:
            cart_message += f"- {item.name} - ₹{item.price:.2f}\n"
        cart_message += f"\nTotal: ₹{self.current_order.total:.2f}"
        messagebox.showinfo("Cart", cart_message)

    def make_payment(self):
        if not self.current_order or not self.current_order.items:
            messagebox.showerror("Error", "Your cart is empty. Add items to proceed.")
            return
        payment_window = tk.Toplevel(self.root)
        payment_window.title("Make Payment")
        payment_window.geometry("400x300")
        payment_window.configure(bg=CustomStyle.BG_COLOR)
        ttk.Label(payment_window, text="PNR Number:", style="Custom.TLabel").grid(row=0, column=0, sticky=tk.W, pady=10)
        pnr_var = tk.StringVar()
        ttk.Entry(payment_window, textvariable=pnr_var, font=CustomStyle.MEDIUM_FONT).grid(row=0, column=1, pady=10, padx=10)
        ttk.Label(payment_window, text="Payment Method:", style="Custom.TLabel").grid(row=1, column=0, sticky=tk.W, pady=10)
        payment_method_var = tk.StringVar(value="COD")
        cod_radio = ttk.Radiobutton(payment_window, text="Cash on Delivery (COD)", variable=payment_method_var, value="COD")
        cod_radio.grid(row=1, column=1, pady=10, padx=10, sticky=tk.W)
        net_banking_radio = ttk.Radiobutton(payment_window, text="Net Banking (Not Working)", variable=payment_method_var, value="Net Banking", state=tk.DISABLED)
        net_banking_radio.grid(row=2, column=1, pady=10, padx=10, sticky=tk.W)

        def process_payment():
            pnr_number = pnr_var.get().strip()
            payment_method = payment_method_var.get()
            if not pnr_number.isdigit() or len(pnr_number) != 10:
                messagebox.showerror("Error", "PNR Number must be a 10-digit number")
                return
            if payment_method == "Net Banking":
                messagebox.showerror("Error", "Net Banking is currently not working. Please choose COD.")
                return
            self.current_order.pnr_number = pnr_number
            save_order(self.current_order)
            receipt = f"Order Receipt:\n"
            receipt += f"Name: {self.current_user.name}\n"
            receipt += f"PNR Number: {pnr_number}\n"
            receipt += "Items:\n"
            for item in self.current_order.items:
                receipt += f"- {item.name} - ₹{item.price:.2f}\n"
            receipt += f"Total: ₹{self.current_order.total:.2f}"
            messagebox.showinfo("Payment Successful", f"{receipt}\n\nPayment successful!")
            payment_window.destroy()

        submit_button = tk.Button(payment_window, text="Pay", command=process_payment, bg=CustomStyle.PRIMARY_COLOR, fg=CustomStyle.WHITE, font=CustomStyle.BUTTON_FONT)
        submit_button.grid(row=3, column=0, columnspan=2, pady=20)

    def cancel_order(self):
        if not self.current_order or not self.current_order.items:
            messagebox.showinfo("Info", "No active order to cancel.")
            return
        receipt = "Order Receipt:\n"
        receipt += f"Name: {self.current_user.name}\n"
        receipt += f"PNR Number: {self.current_order.pnr_number}\n"
        receipt += "Items:\n"
        for item in self.current_order.items:
            receipt += f"- {item.name} - ₹{item.price:.2f}\n"
        receipt += f"Total: ₹{self.current_order.total:.2f}"
        confirm = messagebox.askyesno("Cancel Order", f"{receipt}\n\nAre you sure you want to cancel this order?")
        if confirm:
            self.current_order.clear()
            self.current_order = None
            messagebox.showinfo("Success", "Order canceled successfully.")

    def track_order(self):
        if not self.current_order or not self.current_order.items:
            messagebox.showinfo("Info", "No active order to track. Please place an order first.")
            return

        tracking_window = tk.Toplevel(self.root)
        tracking_window.title("Track Order")
        tracking_window.geometry("400x200")
        tracking_window.configure(bg=CustomStyle.BG_COLOR)

        status_label = tk.Label(tracking_window, text="Tracking your order...", font=CustomStyle.MEDIUM_FONT, bg=CustomStyle.BG_COLOR, fg=CustomStyle.TEXT_COLOR)
        status_label.pack(pady=20)

        def simulate_tracking():
            statuses = [
                ("Preparing your food...", 7500),
                ("Packing your order...", 7500),
                ("Out for delivery...", 7500),
                ("Delivered!", 7500)
            ]

            def update_status(index):
                if index < len(statuses):
                    status, delay = statuses[index]
                    status_label.config(text=status)
                    tracking_window.after(delay, lambda: update_status(index + 1))
                else:
                    status_label.config(text="Order delivered successfully!")
                    tracking_window.after(3000, tracking_window.destroy)

            update_status(0)

        simulate_tracking()

    def logout(self):
        self.current_user = None
        self.current_order = None
        self.setup_login_ui()

# Run the app
if __name__ == "__main__":
    root = tk.Tk()
    app = FoodOrderingSystem(root)
    root.mainloop()