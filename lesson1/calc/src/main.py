from dataclasses import field
import flet as ft
import math


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK

@ft.control
class SciButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.GREY_900
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class CalculatorApp(ft.Container):
    def init(self):
        self.reset()
        self.width = 580
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=20)

        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[self.result],
                    alignment=ft.MainAxisAlignment.END,
                ),
                ft.Row(
                    controls=[
                        SciButton(content="π", on_click=self.button_clicked),
                        SciButton(content="e", on_click=self.button_clicked),
                        ExtraActionButton(content="AC", on_click=self.button_clicked),
                        ExtraActionButton(content="+/-", on_click=self.button_clicked),
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        SciButton(content="sin", on_click=self.button_clicked),
                        SciButton(content="cos", on_click=self.button_clicked),
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        SciButton(content="tan", on_click=self.button_clicked),
                        SciButton(content="√", on_click=self.button_clicked),
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        SciButton(content="x²", on_click=self.button_clicked),
                        SciButton(content="log", on_click=self.button_clicked),
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        SciButton(content="ln", on_click=self.button_clicked),
                        SciButton(content="x!", on_click=self.button_clicked),
                        DigitButton(
                            content="0", expand=2, on_click=self.button_clicked
                        ),
                        DigitButton(content=".", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
            ]
        )

    def button_clicked(self, e):
        data = e.control.content
        print(f"Button clicked with data = {data}")
        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.reset()

        elif data in ("1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "."):
            if self.result.value == "0" or self.new_operand:
                self.result.value = data
                self.new_operand = False
            else:
                self.result.value = self.result.value + data

        elif data in ("+", "-", "*", "/"):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.operator = data
            if self.result.value == "Error":
                self.operand1 = "0"
            else:
                self.operand1 = float(self.result.value)
            self.new_operand = True

        elif data in ("="):
            self.result.value = self.calculate(
                self.operand1, float(self.result.value), self.operator
            )
            self.reset()

        elif data in ("%"):
            self.result.value = float(self.result.value) / 100
            self.reset()

        elif data in ("+/-"):
            if float(self.result.value) > 0:
                self.result.value = "-" + str(self.result.value)

            elif float(self.result.value) < 0:
                self.result.value = str(
                    self.format_number(abs(float(self.result.value)))
                )

        elif data in ("sin", "cos", "tan", "√", "x²", "log", "ln", "x!"):
            val = float(self.result.value)
            if data == "sin":
                res = math.sin(math.radians(val))
            elif data == "cos":
                res = math.cos(math.radians(val))
            elif data == "tan":
                res = math.tan(math.radians(val))
            elif data == "√":
                if val < 0:
                    self.result.value = "Error"
                    self.reset()
                    self.update()
                    return
                res = math.sqrt(val)
            elif data == "x²":
                res = val ** 2
            elif data == "log":
                if val <= 0:
                    self.result.value = "Error"
                    self.reset()
                    self.update()
                    return
                res = math.log10(val)
            elif data == "ln":
                if val <= 0:
                    self.result.value = "Error"
                    self.reset()
                    self.update()
                    return
                res = math.log(val)
            elif data == "x!":
                if val < 0 or val % 1 != 0:
                    self.result.value = "Error"
                    self.reset()
                    self.update()
                    return
                res = math.factorial(int(val))

            self.result.value = str(self.format_number(round(res, 10)))
            self.new_operand = True

        elif data in ("π", "e"):
            if data == "π":
                self.result.value = str(round(math.pi, 10))
            elif data == "e":
                self.result.value = str(round(math.e, 10))
            self.new_operand = True

        self.update()

    def format_number(self, num):
        if num % 1 == 0:
            return int(num)
        else:
            return num

    def calculate(self, operand1, operand2, operator):
        if operator == "+":
            return self.format_number(operand1 + operand2)

        elif operator == "-":
            return self.format_number(operand1 - operand2)

        elif operator == "*":
            return self.format_number(operand1 * operand2)

        elif operator == "/":
            if operand2 == 0:
                return "Error"
            else:
                return self.format_number(operand1 / operand2)

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "Appleの電卓のパクリ"
    calc = CalculatorApp()

    page.add(calc)


if __name__ == "__main__":
    ft.run(main)