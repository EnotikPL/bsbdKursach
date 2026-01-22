import tkinter as tk
from tkinter import ttk, messagebox
import psycopg2
from dataclasses import dataclass
from datetime import datetime
import re


@dataclass
class DbConfig:
    host: str = "localhost"
    port: int = 54321
    dbname: str = "Shop1"
    guest_user: str = "client17"
    guest_password: str = "123"


class ShopApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("🛒 Street Shop")
        self.root.geometry("1200x700")
        self.root.configure(bg="#1a1a2e")

        self.conn = None
        self.client_id = None  # <-- хранение ID текущего клиента
        self.current_order_id = None
        self.config = DbConfig()

        self._setup_style()
        self.build_login()

    def _setup_style(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass

        base_bg = "#1a1a2e"
        card_bg = "#16213e"
        accent = "#ff6b6b"
        accent2 = "#4ecdc4"
        success = "#51cf66"
        text_light = "#e0e6ed"

        self.root.configure(bg=base_bg)

        style.configure("TFrame", background=card_bg)
        style.configure("TLabel", background=card_bg, foreground=text_light, font=("Segoe UI", 11))
        style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"), foreground=accent)
        style.configure("TButton", background=accent, foreground="white", font=("Segoe UI", 10, "bold"))
        style.configure("Accent.TButton", background=accent2, foreground="white")
        style.configure("Success.TButton", background=success, foreground="white")
        style.map("TButton", background=[("active", "#ff5252")])
        style.map("Accent.TButton", background=[("active", "#45b7aa")])
        style.map("Success.TButton", background=[("active", "#40c057")])
        style.configure(
            "Treeview",
            rowheight=28,
            background="#0f1a26",
            fieldbackground="#0f1a26",
            foreground=text_light,
            font=("Segoe UI", 10)
        )
        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 11, "bold"),
            background=accent,
            foreground="white"
        )
        style.map("Treeview", background=[("selected", accent)])
        style.configure(
            "TEntry",
            fieldbackground="#2d3b55",
            foreground=text_light,
            font=("Segoe UI", 10)
        )
        style.map("TEntry", fieldbackground=[("focus", "#3e4f6d")])

    # ---------- ЛОГИН ----------
    def build_login(self):
        self.login_frame = tk.Frame(self.root, bg="#1a1a2e", padx=40, pady=60)
        self.login_frame.pack(fill="both", expand=True)

        title = tk.Label(
            self.login_frame,
            text="🛒 Street Shop",
            font=("Segoe UI", 36, "bold"),
            fg="#ff6b6b",
            bg="#1a1a2e"
        )
        title.pack(pady=(0, 40))

        reg_btn = tk.Button(
            self.login_frame,
            text="➕ НОВЫЙ ПОЛЬЗОВАТЕЛЬ",
            command=self.show_register,
            font=("Segoe UI", 14, "bold"),
            bg="#4ecdc4",
            fg="white",
            relief="flat",
            bd=0,
            padx=60,
            pady=15,
            cursor="hand2",
            activebackground="#45b7aa",
            activeforeground="white"
        )
        reg_btn.pack(pady=20)

        login_card = tk.Frame(
            self.login_frame,
            bg="#16213e",
            relief="flat",
            bd=20,
            padx=60,
            pady=40
        )
        login_card.pack(pady=20)

        tk.Label(
            login_card,
            text="👤 Логин",
            font=("Segoe UI", 12, "bold"),
            fg="#4ecdc4",
            bg="#16213e"
        ).pack(pady=10)

        self.entry_user = tk.Entry(
            login_card,
            font=("Segoe UI", 14),
            bg="#2d3b55",
            fg="#e0e6ed",
            relief="flat",
            bd=10,
            insertbackground="#4ecdc4",
            width=28,
            justify="center"
        )
        self.entry_user.pack(pady=8)
        self.entry_user.focus()

        tk.Label(
            login_card,
            text="🔒 Пароль",
            font=("Segoe UI", 12, "bold"),
            fg="#4ecdc4",
            bg="#16213e"
        ).pack(pady=10)

        self.entry_pass = tk.Entry(
            login_card,
            font=("Segoe UI", 14),
            bg="#2d3b55",
            fg="#e0e6ed",
            show="*",
            relief="flat",
            bd=10,
            insertbackground="#4ecdc4",
            width=28,
            justify="center"
        )
        self.entry_pass.pack(pady=8)

        login_btn = tk.Button(
            login_card,
            text="🚀 ВОЙТИ",
            command=self.handle_login,
            font=("Segoe UI", 14, "bold"),
            bg="#ff6b6b",
            fg="white",
            relief="flat",
            bd=0,
            padx=50,
            pady=12,
            cursor="hand2",
            activebackground="#ff5252",
            activeforeground="white"
        )
        login_btn.pack(pady=30)

        self.root.bind("<Return>", lambda e: self.handle_login())

    # ---------- РЕГИСТРАЦИЯ ----------
    def show_register(self):
        reg_win = tk.Toplevel(self.root)
        reg_win.title("➕ Регистрация нового клиента")
        reg_win.geometry("500x650")
        reg_win.configure(bg="#1a1a2e")
        reg_win.resizable(False, False)
        reg_win.transient(self.root)
        reg_win.grab_set()

        tk.Label(
            reg_win,
            text="📝 Создать аккаунт",
            font=("Segoe UI", 24, "bold"),
            fg="#ff6b6b",
            bg="#1a1a2e"
        ).pack(pady=20)

        tk.Label(
            reg_win,
            text="📱 Номер телефона:",
            font=("Segoe UI", 12, "bold"),
            fg="#4ecdc4",
            bg="#1a1a2e"
        ).pack(pady=(10, 5))
        phone_entry = tk.Entry(
            reg_win,
            font=("Segoe UI", 14),
            bg="#2d3b55",
            fg="#e0e6ed",
            width=30,
            relief="flat",
            bd=5
        )
        phone_entry.pack(pady=5)

        tk.Label(
            reg_win,
            text="✉️ Email (логин):",
            font=("Segoe UI", 12, "bold"),
            fg="#4ecdc4",
            bg="#1a1a2e"
        ).pack(pady=(20, 5))
        email_entry = tk.Entry(
            reg_win,
            font=("Segoe UI", 14),
            bg="#2d3b55",
            fg="#e0e6ed",
            width=30,
            relief="flat",
            bd=5
        )
        email_entry.pack(pady=5)

        tk.Label(
            reg_win,
            text="🎂 Дата рождения (YYYY-MM-DD):",
            font=("Segoe UI", 12, "bold"),
            fg="#4ecdc4",
            bg="#1a1a2e"
        ).pack(pady=(20, 5))
        birth_entry = tk.Entry(
            reg_win,
            font=("Segoe UI", 14),
            bg="#2d3b55",
            fg="#e0e6ed",
            width=30,
            relief="flat",
            bd=5
        )
        birth_entry.pack(pady=5)
        birth_entry.insert(0, "2000-01-01")

        def do_register():
            phone = phone_entry.get().strip()
            email = email_entry.get().strip()
            birth_str = birth_entry.get().strip()

            if not re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email):
                messagebox.showerror("❌", "Email: только латинские буквы и цифры\nПример: test@gmail.com")
                return

            if not all([phone, email, birth_str]):
                messagebox.showerror("❌", "Заполните все поля!")
                return

            try:
                birth = datetime.strptime(birth_str, "%Y-%m-%d").date()
            except ValueError:
                messagebox.showerror("❌", "Дата в формате YYYY-MM-DD\nПример: 2000-01-01")
                return

            reg_conn = None
            try:
                reg_conn = psycopg2.connect(
                    host=self.config.host,
                    port=self.config.port,
                    dbname=self.config.dbname,
                    user=self.config.guest_user,
                    password=self.config.guest_password
                )
                reg_conn.autocommit = False

                with reg_conn.cursor() as cur:
                    cur.execute(
                        "SELECT * FROM register_client_user(%s, %s, %s);",
                        (phone, email, birth)
                    )
                    client_id, username, db_pass = cur.fetchone()

                reg_conn.commit()

                messagebox.showinfo(
                    "✅ РЕГИСТРАЦИЯ УСПЕШНА!",
                    f"👤 Клиент ID: {client_id}\n🔑 Логин: {username}\n🔒 Пароль: {db_pass}\n\n💡 Сохраните пароль!"
                )
                reg_win.destroy()

            except Exception as e:
                if reg_conn:
                    reg_conn.rollback()
                messagebox.showerror("❌ Ошибка регистрации", str(e))
            finally:
                if reg_conn:
                    reg_conn.close()

        tk.Button(
            reg_win,
            text="🚀 СОЗДАТЬ Аккаунт",
            command=do_register,
            font=("Segoe UI", 16, "bold"),
            bg="#51cf66",
            fg="white",
            relief="flat",
            bd=0,
            padx=60,
            pady=15,
            cursor="hand2"
        ).pack(pady=40)

    # ---------- ЛОГИН ----------
    def handle_login(self):
        user = self.entry_user.get().strip()
        password = self.entry_pass.get().strip()

        if not user:
            messagebox.showwarning("Ошибка", "Введите логин.")
            return

        try:
            self.conn = psycopg2.connect(
                host=self.config.host,
                port=self.config.port,
                dbname=self.config.dbname,
                user=self.config.guest_user,
                password=self.config.guest_password
            )
            self.conn.autocommit = True

            with self.conn.cursor() as cur:
                cur.execute("SELECT client_login(%s);", (user,))
                self.client_id = cur.fetchone()[0]

        except psycopg2.Error as e:
            if self.conn:
                self.conn.close()
                self.conn = None
            messagebox.showerror("Ошибка входа", e.pgerror or str(e))
            return

        self.login_frame.destroy()
        self.build_main()


            # ---------- ОСНОВНОЕ ОКНО ----------
    def build_main(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        self.top_bar = tk.Frame(self.root, bg="#0f1a26", height=60)
        self.top_bar.pack(fill="x")
        self.top_bar.pack_propagate(False)

        exit_btn = tk.Button(
            self.top_bar,
            text=" Выход",
            command=self.logout,
            font=("Segoe UI", 12, "bold"),
            bg="#ff6b6b",
            fg="white",
            relief="flat",
            padx=20,
            pady=12,
            cursor="hand2"
        )
        exit_btn.pack(side="right", padx=20, pady=15)

        tk.Label(
            self.top_bar,
            text="🛒 Street Shop",
            font=("Segoe UI", 20, "bold"),
            fg="#ff6b6b",
            bg="#0f1a26"
        ).pack(side="left", padx=20, pady=15)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=20)

        self.build_client_tabs()

    # ---------- ВКЛАДКИ ----------
    def build_client_tabs(self):
        orders_frame = ttk.Frame(self.notebook, padding=8)
        products_frame = ttk.Frame(self.notebook, padding=8)
        checks_frame = ttk.Frame(self.notebook, padding=8)
        profile_frame = ttk.Frame(self.notebook, padding=8)

        self.notebook.add(orders_frame, text="📦 Мои заказы")
        self.notebook.add(products_frame, text="🛍️ Товары")
        self.notebook.add(checks_frame, text="💰 Чеки")
        self.notebook.add(profile_frame, text="👤 Профиль")

        # --- Заказы ---
        filter_bar = ttk.Frame(orders_frame)
        filter_bar.pack(fill="x", pady=10)

        ttk.Label(filter_bar, text="Статус:", font=("Segoe UI", 10, "bold")).pack(side="left")
        self.order_status = ttk.Combobox(
            filter_bar, values=["", "Ожидает", "Оплачен", "Отменён"], width=14
        )
        self.order_status.pack(side="left", padx=4)

        ttk.Button(filter_bar, text="🔄 Обновить", command=self.load_orders).pack(side="left", padx=4)
        ttk.Button(filter_bar, text="📝 Создать заказ", command=self.create_order).pack(side="left", padx=4)
        ttk.Button(filter_bar, text="📋 Состав заказа", command=self.show_order_items).pack(side="left", padx=4)

        self.orders_tree = ttk.Treeview(
            orders_frame, columns=("id", "date", "status", "method", "sum"),
            show="headings", height=14
        )
        for col, title, width in [
            ("id", "Номер", 80), ("date", "Дата", 100), ("status", "Статус", 100),
            ("method", "Оплата", 120), ("sum", "Сумма", 100)
        ]:
            self.orders_tree.heading(col, text=title)
            self.orders_tree.column(col, width=width, anchor="w")
        self.orders_tree.pack(fill="both", expand=True, pady=10)

        order_actions = ttk.Frame(orders_frame)
        order_actions.pack(fill="x", pady=10)
        ttk.Label(order_actions, text="💳 ID заказа для оплаты:").pack(side="left")
        self.entry_pay_order = ttk.Entry(order_actions, width=12)
        self.entry_pay_order.pack(side="left", padx=4)
        ttk.Button(order_actions, text="💳 Оплатить заказ", command=self.complete_order).pack(side="left", padx=10)

        self.order_info_label = ttk.Label(orders_frame, text="⏳ Нет активного заказа")
        self.order_info_label.pack(pady=5)

        # --- Товары ---
        products_top = ttk.Frame(products_frame)
        products_top.pack(fill="x", pady=10)

        ttk.Label(products_top, text="🔍 Поиск:", font=("Segoe UI", 10, "bold")).pack(side="left", padx=5)
        self.search_entry = ttk.Entry(products_top, width=25, font=("Segoe UI", 11))
        self.search_entry.pack(side="left", padx=5)
        self.search_entry.bind("<KeyRelease>", lambda e: self.refresh_products())

        ttk.Button(products_top, text="🔄 Обновить товары", command=self.refresh_products).pack(side="right")

        self.products_tree = ttk.Treeview(
            products_frame, columns=("id", "name", "genre", "price", "stock", "age"),
            show="headings", height=14
        )
        for col, title, width in [
            ("id", "ID", 60), ("name", "Название", 250), ("genre", "Жанр", 140),
            ("price", "💰 Цена", 90), ("stock", "📦 Остаток", 90), ("age", "🎯 Возраст", 80)
        ]:
            self.products_tree.heading(col, text=title)
            self.products_tree.column(col, width=width, anchor="w")
        self.products_tree.pack(fill="both", expand=True, pady=10)

        add_bar = ttk.Frame(products_frame)
        add_bar.pack(fill="x", pady=10)
        ttk.Label(add_bar, text="🛒 ID заказа:").pack(side="left")
        self.entry_order_id = ttk.Entry(add_bar, width=10)
        self.entry_order_id.pack(side="left", padx=4)
        ttk.Label(add_bar, text="📊 Кол-во:").pack(side="left", padx=(20, 0))
        self.entry_qty = ttk.Entry(add_bar, width=6)
        self.entry_qty.pack(side="left", padx=4)
        self.entry_qty.insert(0, "1")
        ttk.Button(add_bar, text="➕ Добавить товар", command=self.add_product_to_order).pack(side="left", padx=10)

        # --- Чеки ---
        self.checks_tree = ttk.Treeview(
            checks_frame, columns=("num", "order", "date"),
            show="headings", height=14
        )
        for col, title, width in [
            ("num", "💰 Фискальный №", 160), ("order", "Заказ", 100), ("date", "Дата", 120)
        ]:
            self.checks_tree.heading(col, text=title)
            self.checks_tree.column(col, width=width, anchor="w")
        self.checks_tree.pack(fill="both", expand=True, pady=10)

        # --- Профиль ---
        profile_box = ttk.Frame(profile_frame, padding=30)
        profile_box.pack(padx=20, pady=20, fill="x")

        ttk.Label(profile_box, text="👤 ID клиента:", font=("Segoe UI", 11, "bold")).grid(row=0, column=0, sticky="w", pady=8)
        ttk.Label(profile_box, text="📞 Телефон:", font=("Segoe UI", 11, "bold")).grid(row=1, column=0, sticky="w", pady=8)
        ttk.Label(profile_box, text="✉️ Email:", font=("Segoe UI", 11, "bold")).grid(row=2, column=0, sticky="w", pady=8)
        ttk.Label(profile_box, text="🎂 Дата рождения:", font=("Segoe UI", 11, "bold")).grid(row=3, column=0, sticky="w", pady=8)

        self.lbl_id = ttk.Label(profile_box, text="---", font=("Segoe UI", 12, "bold"))
        self.ent_phone = ttk.Entry(profile_box, width=25)
        self.ent_email = ttk.Entry(profile_box, width=25)
        self.ent_birth = ttk.Entry(profile_box, width=25)

        self.lbl_id.grid(row=0, column=1, sticky="w", padx=15, pady=8)
        self.ent_phone.grid(row=1, column=1, sticky="w", padx=15, pady=8)
        self.ent_email.grid(row=2, column=1, sticky="w", padx=15, pady=8)
        self.ent_birth.grid(row=3, column=1, sticky="w", padx=15, pady=8)

        ttk.Button(profile_box, text=" Сохранить", command=self.save_profile).grid(row=4, column=0, columnspan=2, pady=20)

        self.load_orders()
        self.refresh_products()
        self.load_checks()
        self.load_profile()

    # ---------- ДАННЫЕ ----------
    def _fill_tree(self, tree: ttk.Treeview, query: str, params=None):
        params = params or []
        for item in tree.get_children():
            tree.delete(item)
        if not self.conn:
            return
        try:
            with self.conn.cursor() as cur:
                cur.execute(query, params)
                for r in cur.fetchall():
                    tree.insert("", "end", values=r)
        except Exception as e:
            messagebox.showerror("Ошибка запроса", str(e))

    def load_orders(self):
        status = self.order_status.get().strip()
        self._fill_tree(self.orders_tree, "SELECT * FROM client_orders(%s,%s);",
                        [self.client_id, status or None])

    def load_products(self):
        self._fill_tree(self.products_tree, "SELECT * FROM client_products(%s);",
                        [self.search_entry.get().strip()])

    def refresh_products(self):
        self.load_products()

    def load_checks(self):
        self._fill_tree(self.checks_tree, "SELECT * FROM client_checks(%s);",
                        [self.client_id])

    def load_profile(self):
        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT * FROM client_info(%s);", (self.client_id,))
                cid, phone, email, birth = cur.fetchone()
            self.lbl_id.config(text=str(cid))
            self.ent_phone.delete(0, tk.END)
            self.ent_phone.insert(0, phone or "")
            self.ent_email.delete(0, tk.END)
            self.ent_email.insert(0, email or "")
            self.ent_birth.delete(0, tk.END)
            self.ent_birth.insert(0, birth.isoformat() if birth else "")
        except Exception as e:
            messagebox.showerror("Ошибка профиля", str(e))

    # ---------- ОПЕРАЦИИ ----------
    def create_order(self):
        try:
            with self.conn.cursor() as cur:
                cur.execute("SELECT client_create_order(%s,%s);",
                            (self.client_id, "Безналичный"))
                new_id = cur.fetchone()[0]
            self.entry_order_id.delete(0, tk.END)
            self.entry_order_id.insert(0, str(new_id))
            self.entry_pay_order.delete(0, tk.END)
            self.entry_pay_order.insert(0, str(new_id))
            self.current_order_id = new_id
            self.order_info_label.config(text=f" Активный заказ: {new_id}")
            self.load_orders()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def show_order_items(self):
        sel = self.orders_tree.selection()
        if not sel:
            messagebox.showwarning("⚠️", "Выберите заказ.")
            return
        order_id = self.orders_tree.item(sel[0])["values"][0]
        self.open_items_window(order_id)

    def open_items_window(self, order_id):
        win = tk.Toplevel(self.root)
        win.title(f"📦 Заказ #{order_id}")
        win.geometry("800x500")
        win.configure(bg="#1a1a2e")

        tree = ttk.Treeview(win, columns=("id", "name", "qty", "price", "sum"), show="headings")
        for col, title in [
            ("id", "ID"), ("name", "Товар"), ("qty", "Кол-во"), ("price", "Цена"), ("sum", "Сумма")
        ]:
            tree.heading(col, text=title)
        tree.pack(fill="both", expand=True)

        ttk.Button(win, text="💳 Оплатить", command=lambda: self.complete_order(order_id, win)).pack()

        self._fill_tree(tree, "SELECT * FROM client_order_items(%s);", [order_id])


    def add_product_to_order(self):
        sel = self.products_tree.selection()
        if not sel:
            messagebox.showwarning("⚠️", "Выберите товар.")
            return

        try:
            order_id = int(self.entry_order_id.get())
            qty = int(self.entry_qty.get())
        except ValueError:
            messagebox.showwarning("⚠️", "ID и количество должны быть числами.")
            return

        product_id = self.products_tree.item(sel[0])["values"][0]

        try:
            with self.conn.cursor() as cur:
                cur.execute( "SELECT client_add_item(%s,%s,%s);", (order_id, product_id, qty))
            self.load_orders()
            self.refresh_products()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    def complete_order(self, order_id=None, win=None):
        try:
            if order_id is None:
                order_id = int(self.entry_pay_order.get())
            with self.conn.cursor() as cur:
                cur.execute("SELECT client_complete_order(%s);", (order_id,))
                fiscal = cur.fetchone()[0]
            self.load_orders()
            self.refresh_products()
            self.load_checks()
            self.order_info_label.config(text=" Нет активного заказа")
            if win:
                win.destroy()
        except Exception as e:
            messagebox.showerror("Ошибка оплаты", str(e))

    def save_profile(self):
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    "SELECT client_update_profile(%s,%s,%s,%s);",
                    (self.client_id,
                     self.ent_phone.get() or None,
                     self.ent_email.get() or None,
                     self.ent_birth.get() or None)
                )
            self.load_profile()
        except Exception as e:
            messagebox.showerror("Ошибка профиля", str(e))

    def logout(self):
        if self.conn:
            self.conn.close()
        self.conn = None
        self.client_id = None
        for w in self.root.winfo_children():
            w.destroy()
        self._setup_style()
        self.build_login()


if __name__ == "__main__":
    root = tk.Tk()
    app = ShopApp(root)
    root.mainloop()
