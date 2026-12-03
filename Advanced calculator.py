import ast
import math
import operator
from tkinter import BOTH, END, RIGHT, Button, Entry, Frame, Label, Tk


class AdvancedCalculator:
    def __init__(self, root):
        self.root = root
        self.root.title("Advanced Calculator")
        self.root.configure(bg="#17191f")
        self.root.geometry("460x650")
        self.root.minsize(460, 650)
        self.root.resizable(False, False)
        self.expression = ""
        self.history = []
        self.memory = 0.0
        self.angle_mode = "DEG"
        self.allowed_names = {
            "pi": math.pi,
            "e": math.e,
            "tau": math.tau,
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "asin": math.asin,
            "acos": math.acos,
            "atan": math.atan,
            "sqrt": math.sqrt,
            "log": math.log10,
            "ln": math.log,
            "exp": math.exp,
            "abs": abs,
            "floor": math.floor,
            "ceil": math.ceil,
        }
        self.binary_operators = {
            ast.Add: operator.add,
            ast.Sub: operator.sub,
            ast.Mult: operator.mul,
            ast.Div: operator.truediv,
            ast.FloorDiv: operator.floordiv,
            ast.Mod: operator.mod,
            ast.Pow: operator.pow,
        }
        self.unary_operators = {
            ast.UAdd: operator.pos,
            ast.USub: operator.neg,
            ast.Invert: operator.invert,
        }
        self.build_ui()

    def build_ui(self):
        display_frame = Frame(
            self.root,
            bg="#17191f",
            padx=16,
            pady=14,
        )
        display_frame.pack(fill=BOTH)

        self.status_label = Label(
            display_frame,
            text="DEG  |  M: 0",
            anchor="w",
            font=("Segoe UI", 10),
            fg="#9da4b2",
            bg="#17191f",
            pady=5,
        )
        self.status_label.pack(fill=BOTH)

        self.display = Entry(
            display_frame,
            font=("Segoe UI Semibold", 26),
            justify=RIGHT,
            bd=0,
            relief="flat",
            highlightthickness=0,
            fg="#f4f6fb",
            bg="#232630",
            insertbackground="#f4f6fb",
            insertontime=0,
        )
        self.display.pack(fill=BOTH, ipady=12)

        button_frame = Frame(
            self.root,
            bg="#17191f",
            padx=16,
            pady=16,
        )
        button_frame.pack(expand=True, fill=BOTH)

        rows = [
            ["MC", "MR", "M+", "M-", "C", "<-"],
            ["DEG", "(", ")", "sqrt(", "x^2", "x^3"],
            ["sin(", "cos(", "tan(", "log(", "ln(", "1/x"],
            ["7", "8", "9", "/", "%", "pi"],
            ["4", "5", "6", "*", "x!", "e"],
            ["1", "2", "3", "-", "1e", "="],
            ["0", ".", "+/-", "+", "Ans", "HIST"],
        ]
        for column in range(6):
            button_frame.grid_columnconfigure(column, weight=1, uniform="buttons")

        for row_index, row in enumerate(rows):
            button_frame.grid_rowconfigure(row_index, weight=1, uniform="buttonrows")
            for column_index, text in enumerate(row):
                if text == "=":
                    bg = "#5b7cfa"
                    fg = "#ffffff"
                elif text in {"C", "<-", "DEG"}:
                    bg = "#343944"
                    fg = "#ff9d76"
                elif text in {"+", "-", "*", "/", "%", "^"}:
                    bg = "#303541"
                    fg = "#89a0ff"
                else:
                    bg = "#292c35"
                    fg = "#edf0f7"

                button = Button(
                    button_frame,
                    text=text,
                    command=lambda value=text: self.on_button(value),
                    font=("Segoe UI", 10),
                    bg=bg,
                    fg=fg,
                    activebackground="#414653",
                    activeforeground=fg,
                    relief="flat",
                    bd=1,
                    cursor="hand2",
                )
                button.grid(
                    row=row_index,
                    column=column_index,
                    sticky="nsew",
                    padx=3,
                    pady=3,
                )

        self.display.bind("<Return>", lambda event: self.calculate())
        self.display.bind("<Escape>", lambda event: self.clear())
        self.display.bind("<BackSpace>", lambda event: self.backspace())
        self.display.bind("<KP_Enter>", lambda event: self.calculate())
        self.display.bind(
            "<KeyRelease>",
            lambda event: setattr(self, "expression", self.display.get()),
        )

        self.root.bind("<Configure>", lambda event: None)
        self.display.focus_set()

    def format_number(self, value):
        if isinstance(value, float):
            if math.isclose(value, round(value), rel_tol=1e-12, abs_tol=1e-12):
                value = round(value)
        text = str(value)
        if len(text) > 16:
            text = format(value, ".10g")
        return text

    def update_status(self):
        memory_text = self.format_number(self.memory)
        self.status_label.config(text=f"{self.angle_mode}  |  M: {memory_text}")

    def set_expression(self, text):
        self.expression = text
        self.display.delete(0, END)
        self.display.insert(0, text)
        self.display.icursor(END)

    def on_button(self, text):
        if text == "C":
            self.clear()
        elif text == "<-":
            self.backspace()
        elif text == "=":
            self.calculate()
        elif text == "DEG":
            self.angle_mode = "RAD" if self.angle_mode == "DEG" else "DEG"
            self.update_status()
        elif text.startswith("M"):
            self.memory_action(text)
        elif text == "HIST":
            self.show_history()
        elif text == "Ans":
            if self.history:
                self.insert_text(self.format_number(self.history[-1][1]))
        elif text == "x^2":
            self.insert_text("^2")
        elif text == "x^3":
            self.insert_text("^3")
        elif text == "1/x":
            if self.expression:
                self.set_expression(f"1/({self.expression})")
        elif text == "x!":
            if self.expression:
                self.set_expression(f"fact({self.expression})")
        elif text == "1e":
            self.insert_text("*10^")
        elif text == "%":
            self.insert_text("/100")
        elif text == "+/-":
            self.toggle_sign()
        else:
            self.insert_text(text)

    def insert_text(self, text):
        cursor = self.display.index("insert")
        self.expression = self.expression[:cursor] + text + self.expression[cursor:]
        self.display.delete(0, END)
        self.display.insert(0, self.expression)
        self.display.icursor(cursor + len(text))

    def clear(self):
        self.set_expression("")

    def backspace(self):
        cursor = self.display.index("insert")
        if cursor > 0:
            self.set_expression(self.expression[:cursor - 1] + self.expression[cursor:])
            self.display.icursor(cursor - 1)

    def toggle_sign(self):
        if not self.expression:
            self.insert_text("-")
        elif self.expression.startswith("-"):
            self.set_expression(self.expression[1:])
        else:
            self.set_expression("-(" + self.expression + ")")

    def memory_action(self, action):
        try:
            current = self.safe_eval(self.expression) if self.expression else 0
        except (ValueError, SyntaxError, ArithmeticError, TypeError):
            current = self.history[-1][1] if self.history else 0

        if action == "MC":
            self.memory = 0.0
        elif action == "MR":
            self.insert_text(self.format_number(self.memory))
        elif action == "M+":
            self.memory += current
        elif action == "M-":
            self.memory -= current
        self.update_status()

    def show_history(self):
        if not self.history:
            self.set_expression("No history")
            return
        text = "  |  ".join(
            f"{expression} = {self.format_number(result)}"
            for expression, result in self.history[-5:]
        )
        self.set_expression(text)

    def factorial(self, value):
        if not isinstance(value, int) or value < 0:
            raise ValueError("Factorial needs a non-negative integer")
        return math.factorial(value)

    def evaluate_node(self, node):
        if isinstance(node, ast.Expression):
            return self.evaluate_node(node.body)
        if isinstance(node, ast.Constant):
            if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
                return node.value
            raise ValueError("Invalid number")
        if isinstance(node, ast.Name):
            if node.id in self.allowed_names:
                return self.allowed_names[node.id]
            raise ValueError(f"Unknown function or constant: {node.id}")
        if isinstance(node, ast.BinOp) and type(node.op) in self.binary_operators:
            left = self.evaluate_node(node.left)
            right = self.evaluate_node(node.right)
            if isinstance(node.op, ast.Pow) and abs(left) > 1000000:
                raise ValueError("Number is too large")
            return self.binary_operators[type(node.op)](left, right)
        if isinstance(node, ast.UnaryOp) and type(node.op) in self.unary_operators:
            return self.unary_operators[type(node.op)](self.evaluate_node(node.operand))
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name):
                raise ValueError("Invalid function")
            name = node.func.id
            if name not in self.allowed_names and name != "fact":
                raise ValueError(f"Unknown function: {name}")
            if len(node.args) != 1 or node.keywords:
                raise ValueError("Functions accept one argument")
            argument = self.evaluate_node(node.args[0])
            if name == "fact":
                return self.factorial(argument)
            if name in {"sin", "cos", "tan", "asin", "acos", "atan"}:
                if name in {"sin", "cos", "tan"} and self.angle_mode == "DEG":
                    argument = math.radians(argument)
                value = self.allowed_names[name](argument)
                if name in {"sin", "cos", "tan"} and self.angle_mode == "DEG":
                    value = 0.0 if math.isclose(value, 0, abs_tol=1e-12) else value
                if name in {"asin", "acos", "atan"} and self.angle_mode == "DEG":
                    value = math.degrees(value)
                return value
            return self.allowed_names[name](argument)
        raise ValueError("Invalid expression")

    def safe_eval(self, expression):
        expression = expression.replace("^", "**").replace(" ", "")
        tree = ast.parse(expression, mode="eval")
        result = self.evaluate_node(tree)
        if isinstance(result, complex):
            raise ValueError("Complex results are not supported")
        if not math.isfinite(result):
            raise ValueError("Result is not finite")
        return result

    def calculate(self):
        if not self.expression:
            return
        try:
            expression = self.expression
            result = self.safe_eval(expression)
            self.history.append((expression, result))
            self.set_expression(self.format_number(result))
        except (SyntaxError, ValueError, ArithmeticError, TypeError, OverflowError) as error:
            self.set_expression(f"Error: {error}")


if __name__ == "__main__":
    root = Tk()
    app = AdvancedCalculator(root)
    root.mainloop()
