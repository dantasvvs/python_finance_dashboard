from __future__ import annotations

from collections import defaultdict
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk
from uuid import uuid4

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from app.auth import authenticate
from app.data_manager import load_transactions, save_transactions


class FinanceApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Controle Financeiro Pessoal")
        self.geometry("1280x780")
        self.minsize(1100, 720)
        self.configure(bg="#0f172a")

        self.current_user = None
        self.transactions = []
        self.filtered_transactions = []
        self.selected_id = None
        self.tree_ids = {}
        self.search_trace_id = None

        self.search_var = tk.StringVar()
        self.type_var = tk.StringVar(value="Receita")
        self.description_var = tk.StringVar()
        self.category_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        self.date_var = tk.StringVar(value=datetime.today().strftime("%Y-%m-%d"))

        self._setup_style()
        self._build_login_screen()

    def _setup_style(self) -> None:
        """Define um tema visual moderno usando ttk."""
        style = ttk.Style(self)
        style.theme_use("clam")

        style.configure("Main.TFrame", background="#0f172a")
        style.configure("Card.TFrame", background="#111827")
        style.configure("Panel.TFrame", background="#1e293b")
        style.configure("CardTitle.TLabel", background="#111827", foreground="#f8fafc", font=("Segoe UI", 14, "bold"))
        style.configure("Muted.TLabel", background="#111827", foreground="#94a3b8", font=("Segoe UI", 10))
        style.configure("Heading.TLabel", background="#0f172a", foreground="#f8fafc", font=("Segoe UI", 22, "bold"))
        style.configure("Treeview", background="#0f172a", fieldbackground="#0f172a", foreground="#e2e8f0", rowheight=30, borderwidth=0, font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background="#1d4ed8", foreground="white", font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#2563eb")])

    def _clear_window(self) -> None:
        for widget in self.winfo_children():
            widget.destroy()

    def _build_login_screen(self) -> None:
        self._clear_window()

        wrapper = ttk.Frame(self, style="Main.TFrame", padding=32)
        wrapper.pack(fill="both", expand=True)

        left = ttk.Frame(wrapper, style="Main.TFrame")
        left.pack(side="left", fill="both", expand=True, padx=(0, 20))

        ttk.Label(left, text="Controle Financeiro", style="Heading.TLabel").pack(anchor="w", pady=(120, 10))
        tk.Label(
            left,
            text="Um sistema simples e moderno para registrar receitas,\ndespesas e acompanhar sua saude financeira.",
            bg="#0f172a",
            fg="#cbd5e1",
            font=("Segoe UI", 13),
            justify="left",
        ).pack(anchor="w")

        feature_box = tk.Frame(left, bg="#111827", bd=0, highlightthickness=1, highlightbackground="#1e293b")
        feature_box.pack(anchor="w", pady=24, padx=2)

        for item in [
            "Login local seguro com JSON",
            "CRUD completo de lancamentos",
            "Busca em tempo real",
            "Graficos com receitas, despesas e categorias",
        ]:
            tk.Label(feature_box, text=f"- {item}", bg="#111827", fg="#e2e8f0", font=("Segoe UI", 11), anchor="w").pack(fill="x", padx=18, pady=8)

        login_card = tk.Frame(wrapper, bg="#111827", padx=30, pady=30, highlightthickness=1, highlightbackground="#1e293b")
        login_card.pack(side="right", padx=20, pady=80)

        tk.Label(login_card, text="Entrar", bg="#111827", fg="#f8fafc", font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(login_card, text="Use o acesso padrao para testar o sistema.", bg="#111827", fg="#94a3b8", font=("Segoe UI", 10)).pack(anchor="w", pady=(6, 20))

        self.login_user_var = tk.StringVar()
        self.login_password_var = tk.StringVar()

        self._create_labeled_entry(login_card, "Usuario", self.login_user_var)
        self._create_labeled_entry(login_card, "Senha", self.login_password_var, show="*")

        tk.Label(login_card, text="Usuario: admin  |  Senha: 1234", bg="#111827", fg="#60a5fa", font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 14))

        tk.Button(
            login_card,
            text="Acessar sistema",
            command=self._handle_login,
            bg="#2563eb",
            fg="white",
            activebackground="#1d4ed8",
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 11, "bold"),
            padx=12,
            pady=10,
        ).pack(fill="x")

    def _create_labeled_entry(self, parent: tk.Widget, label: str, variable: tk.StringVar, show: str | None = None) -> None:
        tk.Label(parent, text=label, bg="#111827", fg="#e2e8f0", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(8, 6))
        entry = tk.Entry(
            parent,
            textvariable=variable,
            show=show,
            bg="#0f172a",
            fg="#f8fafc",
            insertbackground="white",
            relief="flat",
            width=30,
            font=("Segoe UI", 11),
        )
        entry.pack(fill="x", ipady=8)

    def _handle_login(self) -> None:
        username = self.login_user_var.get().strip()
        password = self.login_password_var.get().strip()

        if not username or not password:
            messagebox.showwarning("Campos obrigatorios", "Preencha usuario e senha.")
            return

        user = authenticate(username, password)
        if not user:
            messagebox.showerror("Login invalido", "Usuario ou senha incorretos.")
            return

        self.current_user = user
        self.transactions = [
            item for item in load_transactions() if item.get("username") == self.current_user["username"]
        ]
        self.filtered_transactions = list(self.transactions)
        self._build_dashboard()

    def _build_dashboard(self) -> None:
        self._clear_window()

        if self.search_trace_id:
            self.search_var.trace_remove("write", self.search_trace_id)
        self.search_trace_id = self.search_var.trace_add("write", lambda *args: self._filter_transactions())

        root = ttk.Frame(self, style="Main.TFrame", padding=16)
        root.pack(fill="both", expand=True)

        header = tk.Frame(root, bg="#0f172a")
        header.pack(fill="x", pady=(0, 14))

        tk.Label(header, text="Dashboard Financeiro", bg="#0f172a", fg="#f8fafc", font=("Segoe UI", 24, "bold")).pack(side="left")
        tk.Label(
            header,
            text=f"Bem-vindo, {self.current_user['name']}",
            bg="#0f172a",
            fg="#93c5fd",
            font=("Segoe UI", 11, "bold"),
        ).pack(side="right")

        self.cards_frame = tk.Frame(root, bg="#0f172a")
        self.cards_frame.pack(fill="x", pady=(0, 14))

        content = tk.Frame(root, bg="#0f172a")
        content.pack(fill="both", expand=True)

        left_panel = tk.Frame(content, bg="#111827", padx=18, pady=18, highlightthickness=1, highlightbackground="#1f2937")
        left_panel.pack(side="left", fill="y", padx=(0, 12))

        right_panel = tk.Frame(content, bg="#0f172a")
        right_panel.pack(side="right", fill="both", expand=True)

        self._build_form(left_panel)
        self._build_table(right_panel)
        self._build_charts(right_panel)
        self._refresh_all()

    def _build_form(self, parent: tk.Widget) -> None:
        tk.Label(parent, text="Lancamentos", bg="#111827", fg="#f8fafc", font=("Segoe UI", 18, "bold")).pack(anchor="w")
        tk.Label(parent, text="Cadastre receitas e despesas.", bg="#111827", fg="#94a3b8", font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 16))

        self._create_form_entry(parent, "Descricao", self.description_var)
        self._create_form_entry(parent, "Categoria", self.category_var)
        self._create_form_entry(parent, "Valor", self.amount_var)
        self._create_form_entry(parent, "Data (AAAA-MM-DD)", self.date_var)

        tk.Label(parent, text="Tipo", bg="#111827", fg="#e2e8f0", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 6))
        type_menu = ttk.Combobox(parent, textvariable=self.type_var, values=["Receita", "Despesa"], state="readonly", width=26)
        type_menu.pack(fill="x", ipady=5)

        button_row = tk.Frame(parent, bg="#111827")
        button_row.pack(fill="x", pady=(18, 8))

        buttons = [
            ("Salvar", "#2563eb", self._save_transaction),
            ("Atualizar", "#0f766e", self._update_transaction),
            ("Excluir", "#dc2626", self._delete_transaction),
            ("Limpar", "#475569", self._clear_form),
        ]

        for text, color, command in buttons:
            tk.Button(
                button_row,
                text=text,
                command=command,
                bg=color,
                fg="white",
                relief="flat",
                font=("Segoe UI", 10, "bold"),
                padx=12,
                pady=8,
            ).pack(fill="x", pady=4)

    def _create_form_entry(self, parent: tk.Widget, label: str, variable: tk.StringVar) -> None:
        tk.Label(parent, text=label, bg="#111827", fg="#e2e8f0", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(10, 6))
        tk.Entry(
            parent,
            textvariable=variable,
            bg="#0f172a",
            fg="#f8fafc",
            insertbackground="white",
            relief="flat",
            font=("Segoe UI", 10),
        ).pack(fill="x", ipady=7)

    def _build_table(self, parent: tk.Widget) -> None:
        top = tk.Frame(parent, bg="#0f172a")
        top.pack(fill="both", expand=True)

        search_card = tk.Frame(top, bg="#111827", padx=16, pady=16, highlightthickness=1, highlightbackground="#1f2937")
        search_card.pack(fill="x", pady=(0, 12))

        tk.Label(search_card, text="Busca em tempo real", bg="#111827", fg="#f8fafc", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        tk.Label(search_card, text="Filtre por descricao, categoria ou tipo.", bg="#111827", fg="#94a3b8", font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 10))

        tk.Entry(
            search_card,
            textvariable=self.search_var,
            bg="#0f172a",
            fg="#f8fafc",
            insertbackground="white",
            relief="flat",
            font=("Segoe UI", 11),
        ).pack(fill="x", ipady=7)

        table_card = tk.Frame(top, bg="#111827", padx=16, pady=16, highlightthickness=1, highlightbackground="#1f2937")
        table_card.pack(fill="both", expand=True)

        columns = ("descricao", "categoria", "tipo", "valor", "data")
        self.tree = ttk.Treeview(table_card, columns=columns, show="headings", height=11)

        headings = {
            "descricao": "Descricao",
            "categoria": "Categoria",
            "tipo": "Tipo",
            "valor": "Valor",
            "data": "Data",
        }

        for key, title in headings.items():
            self.tree.heading(key, text=title)
            self.tree.column(key, anchor="center", stretch=True, width=130)

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_select_transaction)

    def _build_charts(self, parent: tk.Widget) -> None:
        chart_card = tk.Frame(parent, bg="#111827", padx=16, pady=16, highlightthickness=1, highlightbackground="#1f2937")
        chart_card.pack(fill="both", expand=True, pady=(12, 0))

        tk.Label(chart_card, text="Analise visual", bg="#111827", fg="#f8fafc", font=("Segoe UI", 16, "bold")).pack(anchor="w")
        tk.Label(chart_card, text="Grafico de categorias e comparativo entre receitas e despesas.", bg="#111827", fg="#94a3b8", font=("Segoe UI", 10)).pack(anchor="w", pady=(4, 10))

        self.figure = Figure(figsize=(8.5, 3.3), dpi=100, facecolor="#111827")
        self.ax_bar = self.figure.add_subplot(121)
        self.ax_pie = self.figure.add_subplot(122)
        self.canvas = FigureCanvasTkAgg(self.figure, master=chart_card)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

    def _save_transaction(self) -> None:
        if not self._validate_form():
            return

        transaction = {
            "id": str(uuid4()),
            "description": self.description_var.get().strip(),
            "category": self.category_var.get().strip(),
            "type": self.type_var.get(),
            "amount": round(float(self.amount_var.get().replace(",", ".")), 2),
            "date": self.date_var.get().strip(),
            "username": self.current_user["username"],
        }

        self.transactions.append(transaction)
        self._persist_transactions()
        self._refresh_all()
        self._clear_form()
        messagebox.showinfo("Sucesso", "Lancamento criado com sucesso.")

    def _update_transaction(self) -> None:
        if not self.selected_id:
            messagebox.showwarning("Selecao necessaria", "Selecione um registro para editar.")
            return

        if not self._validate_form():
            return

        for item in self.transactions:
            if item["id"] == self.selected_id:
                item["description"] = self.description_var.get().strip()
                item["category"] = self.category_var.get().strip()
                item["type"] = self.type_var.get()
                item["amount"] = round(float(self.amount_var.get().replace(",", ".")), 2)
                item["date"] = self.date_var.get().strip()
                break

        self._persist_transactions()
        self._refresh_all()
        self._clear_form()
        messagebox.showinfo("Atualizado", "Lancamento atualizado com sucesso.")

    def _delete_transaction(self) -> None:
        if not self.selected_id:
            messagebox.showwarning("Selecao necessaria", "Selecione um registro para excluir.")
            return

        confirmed = messagebox.askyesno("Confirmacao", "Deseja realmente excluir este lancamento?")
        if not confirmed:
            return

        self.transactions = [item for item in self.transactions if item["id"] != self.selected_id]
        self._persist_transactions()
        self._refresh_all()
        self._clear_form()
        messagebox.showinfo("Excluido", "Lancamento removido com sucesso.")

    def _persist_transactions(self) -> None:
        """Salva os lancamentos do usuario atual sem sobrescrever outros usuarios."""
        all_transactions = load_transactions()
        other_users = [item for item in all_transactions if item.get("username") != self.current_user["username"]]
        save_transactions(other_users + self.transactions)

    def _clear_form(self) -> None:
        self.selected_id = None
        self.description_var.set("")
        self.category_var.set("")
        self.amount_var.set("")
        self.type_var.set("Receita")
        self.date_var.set(datetime.today().strftime("%Y-%m-%d"))

    def _validate_form(self) -> bool:
        description = self.description_var.get().strip()
        category = self.category_var.get().strip()
        amount_text = self.amount_var.get().strip().replace(",", ".")
        date_text = self.date_var.get().strip()

        if not all([description, category, amount_text, date_text]):
            messagebox.showwarning("Campos obrigatorios", "Preencha todos os campos do formulario.")
            return False

        try:
            amount = float(amount_text)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Valor invalido", "Informe um valor numerico maior que zero.")
            return False

        try:
            datetime.strptime(date_text, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Data invalida", "Use o formato AAAA-MM-DD.")
            return False

        return True

    def _on_select_transaction(self, event=None) -> None:
        selected = self.tree.selection()
        if not selected:
            return

        item_id = selected[0]
        transaction_id = self.tree_ids.get(item_id)

        for transaction in self.transactions:
            if transaction["id"] == transaction_id:
                self.selected_id = transaction_id
                self.description_var.set(transaction["description"])
                self.category_var.set(transaction["category"])
                self.type_var.set(transaction["type"])
                self.amount_var.set(str(transaction["amount"]))
                self.date_var.set(transaction["date"])
                break

    def _filter_transactions(self) -> None:
        term = self.search_var.get().strip().lower()

        if not term:
            self.filtered_transactions = list(self.transactions)
        else:
            self.filtered_transactions = [
                item
                for item in self.transactions
                if term in item["description"].lower()
                or term in item["category"].lower()
                or term in item["type"].lower()
            ]

        self._refresh_table()
        self._refresh_charts()
        self._refresh_summary_cards()

    def _refresh_all(self) -> None:
        self.filtered_transactions = list(self.transactions)
        self._refresh_table()
        self._refresh_summary_cards()
        self._refresh_charts()

    def _refresh_table(self) -> None:
        for row in self.tree.get_children():
            self.tree.delete(row)

        self.tree_ids = {}

        for transaction in self.filtered_transactions:
            value = f"R$ {transaction['amount']:.2f}".replace(".", ",")
            row_id = self.tree.insert(
                "",
                "end",
                values=(
                    transaction["description"],
                    transaction["category"],
                    transaction["type"],
                    value,
                    transaction["date"],
                ),
            )
            self.tree_ids[row_id] = transaction["id"]

    def _refresh_summary_cards(self) -> None:
        for widget in self.cards_frame.winfo_children():
            widget.destroy()

        receitas = sum(item["amount"] for item in self.filtered_transactions if item["type"] == "Receita")
        despesas = sum(item["amount"] for item in self.filtered_transactions if item["type"] == "Despesa")
        saldo = receitas - despesas

        cards = [
            ("Receitas", receitas, "#16a34a"),
            ("Despesas", despesas, "#dc2626"),
            ("Saldo", saldo, "#2563eb" if saldo >= 0 else "#f59e0b"),
            ("Registros", len(self.filtered_transactions), "#7c3aed"),
        ]

        for title, value, color in cards:
            card = tk.Frame(self.cards_frame, bg="#111827", padx=18, pady=16, highlightthickness=1, highlightbackground="#1f2937")
            card.pack(side="left", fill="x", expand=True, padx=6)
            tk.Label(card, text=title, bg="#111827", fg="#94a3b8", font=("Segoe UI", 10, "bold")).pack(anchor="w")
            display = value if isinstance(value, int) else f"R$ {value:.2f}".replace(".", ",")
            tk.Label(card, text=display, bg="#111827", fg=color, font=("Segoe UI", 18, "bold")).pack(anchor="w", pady=(8, 0))

    def _refresh_charts(self) -> None:
        self.ax_bar.clear()
        self.ax_pie.clear()

        receitas = sum(item["amount"] for item in self.filtered_transactions if item["type"] == "Receita")
        despesas = sum(item["amount"] for item in self.filtered_transactions if item["type"] == "Despesa")

        categories = defaultdict(float)
        for item in self.filtered_transactions:
            if item["type"] == "Despesa":
                categories[item["category"]] += item["amount"]

        self.ax_bar.set_facecolor("#111827")
        self.ax_pie.set_facecolor("#111827")
        self.figure.patch.set_facecolor("#111827")

        self.ax_bar.bar(["Receitas", "Despesas"], [receitas, despesas], color=["#22c55e", "#ef4444"])
        self.ax_bar.set_title("Resumo financeiro", color="white", fontsize=12)
        self.ax_bar.tick_params(axis="x", colors="white")
        self.ax_bar.tick_params(axis="y", colors="white")
        for spine in self.ax_bar.spines.values():
            spine.set_color("#334155")

        if categories:
            self.ax_pie.pie(
                list(categories.values()),
                labels=list(categories.keys()),
                autopct="%1.1f%%",
                textprops={"color": "white", "fontsize": 9},
            )
            self.ax_pie.set_title("Despesas por categoria", color="white", fontsize=12)
        else:
            self.ax_pie.text(0.5, 0.5, "Sem despesas\npara exibir", ha="center", va="center", color="white", fontsize=12)
            self.ax_pie.set_title("Despesas por categoria", color="white", fontsize=12)

        self.figure.tight_layout()
        self.canvas.draw()
