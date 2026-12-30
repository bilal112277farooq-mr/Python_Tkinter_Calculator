import tkinter as tk
from tkinter import messagebox
import math
import ast
import operator


class Calculator:
    """A safe, keyboard-friendly calculator built with Python and Tkinter."""

    def __init__(self, root):
        self.root = root
        self.root.title("Calculator")
        self.root.geometry("360x540")
        self.root.minsize(320, 480)
        self.root.configure(bg="#151923")

        self.expression = ""
        self.display_var = tk.StringVar(value="0")
        self.history_items = []

        self._build_ui()
        self.root.bind("<Key>", self._on_key)

    def _build_ui(self):
        top = tk.Frame(self.root, bg="#151923")
        top.pack(fill="x", padx=18, pady=(18, 8))

        tk.Label(
            top, text="PYTHON CALCULATOR", bg="#151923", fg="#9da8bd",
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        display = tk.Entry(
            self.root, textvariable=self.display_var, justify="right",
            font=("Segoe UI", 27), bg="#202635", fg="#ffffff",
            insertbackground="white", relief="flat", bd=0,
            state="readonly", readonlybackground="#202635"
        )
        display.pack(fill="x", padx=18, ipady=22, pady=(8, 16))

        grid = tk.Frame(self.root, bg="#151923")
        grid.pack(fill="both", expand=True, padx=18, pady=(0, 12))

        buttons = [
            ("C", 0, 0, "utility"), ("⌫", 0, 1, "utility"),
            ("%", 0, 2, "utility"), ("÷", 0, 3, "operator"),
            ("7", 1, 0, "number"), ("8", 1, 1, "number"),
            ("9", 1, 2, "number"), ("×", 1, 3, "operator"),
            ("4", 2, 0, "number"), ("5", 2, 1, "number"),
            ("6", 2, 2, "number"), ("-", 2, 3, "operator"),
            ("1", 3, 0, "number"), ("2", 3, 1, "number"),
            ("3", 3, 2, "number"), ("+", 3, 3, "operator"),
            ("√", 4, 0, "utility"), ("0", 4, 1, "number"),
            (".", 4, 2, "number"), ("=", 4, 3, "equals"),
        ]

        colors = {
            "number": ("#293244", "#ffffff"),
            "utility": ("#39445a", "#e8edf7"),
            "operator": ("#425a86", "#ffffff"),
            "equals": ("#4c8bf5", "#ffffff"),
        }

        for label, row, col, kind in buttons:
            bg, fg = colors[kind]
            button = tk.Button(
                grid, text=label, command=lambda value=label: self.press(value),
                font=("Segoe UI", 16, "bold"), bg=bg, fg=fg,
                activebackground="#607eae", activeforeground="#ffffff",
                relief="flat", bd=0, cursor="hand2"
            )
            button.grid(row=row, column=col, sticky="nsew", padx=4, pady=4, ipady=12)

        for row in range(5):
            grid.rowconfigure(row, weight=1)
        for col in range(4):
            grid.columnconfigure(col, weight=1)

        bottom = tk.Frame(self.root, bg="#151923")
        bottom.pack(fill="x", padx=18, pady=(0, 14))
        tk.Button(
            bottom, text="View history", command=self.show_history,
            bg="#202635", fg="#cbd5e1", activebackground="#303c52",
            relief="flat", bd=0, cursor="hand2", font=("Segoe UI", 10)
        ).pack(side="left", ipady=6, ipadx=10)
        tk.Label(
            bottom, text="Enter = calculate  •  Esc = clear",
            bg="#151923", fg="#77839a", font=("Segoe UI", 8)
        ).pack(side="right")

    def press(self, value):
        if value == "C":
            self.clear()
        elif value == "⌫":
            self.expression = self.expression[:-1]
            self._refresh()
        elif value == "=":
            self.calculate()
        elif value == "√":
            self.square_root()
        elif value == "%":
            self.percentage()
        else:
            mapping = {"×": "*", "÷": "/"}
            self.expression += mapping.get(value, value)
            self._refresh()

    def _refresh(self):
        self.display_var.set(self.expression if self.expression else "0")

    def clear(self):
        self.expression = ""
        self._refresh()

    def percentage(self):
        if not self.expression:
            return
        try:
            value = self._safe_eval(self.expression)
            self.expression = self._format(value / 100)
            self._refresh()
        except Exception:
            self._error("Invalid expression")

    def square_root(self):
        if not self.expression:
            return
        try:
            value = self._safe_eval(self.expression)
            if value < 0:
                raise ValueError("Cannot calculate square root of a negative number.")
            result = math.sqrt(value)
            self.history_items.append(f"√({self._format(value)}) = {self._format(result)}")
            self.expression = self._format(result)
            self._refresh()
        except Exception as exc:
            self._error(str(exc) or "Invalid expression")

    def calculate(self):
        if not self.expression:
            return
        try:
            original = self.expression
            result = self._safe_eval(original)
            formatted = self._format(result)
            self.history_items.append(f"{original.replace('*', '×').replace('/', '÷')} = {formatted}")
            self.expression = formatted
            self._refresh()
        except ZeroDivisionError:
            self._error("Cannot divide by zero.")
        except Exception:
            self._error("Please enter a valid calculation.")

    def _safe_eval(self, expression):
        """Evaluate only numeric arithmetic; never execute arbitrary Python code."""
        tree = ast.parse(expression, mode="eval")

        binary_ops = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.Pow: operator.pow,
            ast.Mod: operator.mod,
        }
        unary_ops = {ast.UAdd: operator.pos, ast.USub: operator.neg}

        def visit(node):
            if isinstance(node, ast.Expression):
                return visit(node.body)
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                return node.value
            if isinstance(node, ast.BinOp) and type(node.op) in binary_ops:
                return binary_ops[type(node.op)](visit(node.left), visit(node.right))
            if isinstance(node, ast.UnaryOp) and type(node.op) in unary_ops:
                return unary_ops[type(node.op)](visit(node.operand))
            raise ValueError("Unsupported expression")

        result = visit(tree)
        if not math.isfinite(float(result)):
            raise ValueError("Result is too large or not finite.")
        return result

    @staticmethod
    def _format(value):
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return f"{value:.10g}"

    def _error(self, message):
        messagebox.showerror("Calculator", message)

    def show_history(self):
        window = tk.Toplevel(self.root)
        window.title("Calculation History")
        window.geometry("340x300")
        window.configure(bg="#202635")

        tk.Label(
            window, text="Calculation History", bg="#202635", fg="white",
            font=("Segoe UI", 14, "bold")
        ).pack(anchor="w", padx=14, pady=12)

        box = tk.Listbox(
            window, bg="#293244", fg="white", font=("Segoe UI", 10),
            relief="flat", highlightthickness=0
        )
        box.pack(fill="both", expand=True, padx=14, pady=(0, 10))
        for item in self.history_items[-100:]:
            box.insert(tk.END, item)
        if not self.history_items:
            box.insert(tk.END, "No calculations yet.")

        tk.Button(
            window, text="Close", command=window.destroy,
            bg="#4c8bf5", fg="white", relief="flat"
        ).pack(pady=(0, 12), ipadx=12, ipady=4)

    def _on_key(self, event):
        if event.keysym == "Return":
            self.calculate()
        elif event.keysym == "Escape":
            self.clear()
        elif event.keysym == "BackSpace":
            self.press("⌫")
        elif event.char in "0123456789.+-*/()%":
            self.expression += event.char
            self._refresh()


if __name__ == "__main__":
    root = tk.Tk()
    Calculator(root)
    root.mainloop()
