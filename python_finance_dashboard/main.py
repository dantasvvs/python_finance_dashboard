from app.ui import FinanceApp


def main() -> None:
    """Ponto de entrada da aplicacao desktop."""
    app = FinanceApp()
    app.mainloop()


if __name__ == "__main__":
    main()
