from __future__ import annotations

import argparse
import random
from dataclasses import dataclass
from typing import Callable

import sympy as sp


# -----------------------------
# Ausdrucks- und Gleichungstypen
# -----------------------------

class Expr:
    """Basisklasse für Terme."""

    def to_sympy(self) -> sp.Expr:
        raise NotImplementedError

    def simplified(self) -> Expr:
        return SympyExpr(sp.simplify(self.to_sympy()))

    def __add__(self, other: Expr) -> Expr:
        return SympyExpr(self.to_sympy() + other.to_sympy()).simplified()

    def __sub__(self, other: Expr) -> Expr:
        return SympyExpr(self.to_sympy() - other.to_sympy()).simplified()

    def __mul__(self, other: Expr) -> Expr:
        return SympyExpr(self.to_sympy() * other.to_sympy()).simplified()

    def __truediv__(self, other: Expr) -> Expr:
        return SympyExpr(self.to_sympy() / other.to_sympy()).simplified()

    def pretty(self) -> str:
        return str(self.to_sympy()).replace("**", "^")


@dataclass(frozen=True)
class Int(Expr):
    value: int

    def to_sympy(self) -> sp.Expr:
        return sp.Integer(self.value)

    def __repr__(self) -> str:
        return f"Int({self.value})"


@dataclass(frozen=True)
class Var(Expr):
    name: str

    def to_sympy(self) -> sp.Expr:
        return sp.Symbol(self.name)

    def __repr__(self) -> str:
        return f'Var("{self.name}")'


@dataclass(frozen=True)
class SympyExpr(Expr):
    value: sp.Expr

    def to_sympy(self) -> sp.Expr:
        return self.value

    def __repr__(self) -> str:
        return f"SympyExpr({repr(str(self.value))})"


@dataclass(frozen=True)
class Equals:
    lhs: Expr
    rhs: Expr

    def to_sympy(self) -> sp.Equality:
        return sp.Eq(self.lhs.to_sympy(), self.rhs.to_sympy())

    def pretty(self) -> str:
        return f"{self.lhs.pretty()} = {self.rhs.pretty()}"

    def __repr__(self) -> str:
        return f"Equals({self.lhs!r}, {self.rhs!r})"

    # Äquivalenzumformungen:

    def add(self, expr: Expr) -> Equals:
        return Equals(
            (self.lhs + expr).simplified(),
            (self.rhs + expr).simplified(),
        )

    def subtract(self, expr: Expr) -> Equals:
        return Equals(
            (self.lhs - expr).simplified(),
            (self.rhs - expr).simplified(),
        )

    def multiply(self, factor: int) -> Equals:
        if factor == 0:
            raise ValueError("Multiplikation mit 0 ist keine Äquivalenzumformung.")

        return Equals(
            (self.lhs * Int(factor)).simplified(),
            (self.rhs * Int(factor)).simplified(),
        )

    def divide(self, divisor: int) -> Equals:
        if divisor == 0:
            raise ValueError("Division durch 0 ist nicht erlaubt.")

        return Equals(
            (self.lhs / Int(divisor)).simplified(),
            (self.rhs / Int(divisor)).simplified(),
        )

    def normalize(self) -> Equals:
        """Vereinfacht beide Seiten syntaktisch, ohne die Lösungsmenge zu ändern."""
        return Equals(self.lhs.simplified(), self.rhs.simplified())


# -----------------------------
# Transformationen
# -----------------------------

@dataclass(frozen=True)
class Transformation:
    description: str
    apply: Callable[[Equals], Equals]
    inverse_description: str
    inverse: Callable[[Equals], Equals]


def int_term(n: int) -> Expr:
    return Int(n)


def x_term(coeff: int, variable: str) -> Expr:
    x = Var(variable)

    if coeff == 1:
        return x

    if coeff == -1:
        return SympyExpr(-x.to_sympy())

    return SympyExpr(coeff * x.to_sympy())


def term_text(expr: Expr) -> str:
    return expr.pretty()


def make_random_transformation(
    rng: random.Random,
    variable: str,
    allow_x_on_both_sides: bool,
) -> Transformation:
    kind_pool = ["add_int", "sub_int", "mul_int"]

    if allow_x_on_both_sides:
        kind_pool += ["add_x", "sub_x"]

    kind = rng.choice(kind_pool)

    if kind == "add_int":
        n = rng.choice([i for i in range(-9, 10) if i != 0])
        term = int_term(n)

        return Transformation(
            description=f"Addiere {term_text(term)} auf beiden Seiten.",
            apply=lambda eq, term=term: eq.add(term),
            inverse_description=f"Subtrahiere {term_text(term)} auf beiden Seiten.",
            inverse=lambda eq, term=term: eq.subtract(term),
        )

    if kind == "sub_int":
        n = rng.choice([i for i in range(-9, 10) if i != 0])
        term = int_term(n)

        return Transformation(
            description=f"Subtrahiere {term_text(term)} auf beiden Seiten.",
            apply=lambda eq, term=term: eq.subtract(term),
            inverse_description=f"Addiere {term_text(term)} auf beiden Seiten.",
            inverse=lambda eq, term=term: eq.add(term),
        )

    if kind == "mul_int":
        factor = rng.choice([-5, -4, -3, -2, 2, 3, 4, 5])

        return Transformation(
            description=f"Multipliziere beide Seiten mit {factor}.",
            apply=lambda eq, factor=factor: eq.multiply(factor),
            inverse_description=f"Dividiere beide Seiten durch {factor}.",
            inverse=lambda eq, factor=factor: eq.divide(factor),
        )

    if kind == "add_x":
        coeff = rng.choice([-3, -2, -1, 1, 2, 3])
        term = x_term(coeff, variable)

        return Transformation(
            description=f"Addiere {term_text(term)} auf beiden Seiten.",
            apply=lambda eq, term=term: eq.add(term),
            inverse_description=f"Subtrahiere {term_text(term)} auf beiden Seiten.",
            inverse=lambda eq, term=term: eq.subtract(term),
        )

    if kind == "sub_x":
        coeff = rng.choice([-3, -2, -1, 1, 2, 3])
        term = x_term(coeff, variable)

        return Transformation(
            description=f"Subtrahiere {term_text(term)} auf beiden Seiten.",
            apply=lambda eq, term=term: eq.subtract(term),
            inverse_description=f"Addiere {term_text(term)} auf beiden Seiten.",
            inverse=lambda eq, term=term: eq.add(term),
        )

    raise AssertionError(f"Unbekannte Transformation: {kind}")


# -----------------------------
# Aufgabenmodell
# -----------------------------

@dataclass(frozen=True)
class Exercise:
    solution_equation: Equals
    task_equation: Equals
    forward_transformations: list[Transformation]

    def solution_value(self, variable: str) -> sp.Expr:
        sol = sp.solve(self.task_equation.to_sympy(), sp.Symbol(variable))

        if len(sol) != 1:
            raise ValueError(f"Erwartet wurde genau eine Lösung, erhalten: {sol}")

        return sol[0]

    def solution_steps(self) -> list[tuple[str, Equals]]:
        """Gibt die Umformungen zurück, mit denen man die Aufgabe löst."""
        steps: list[tuple[str, Equals]] = []
        eq = self.task_equation

        for transformation in reversed(self.forward_transformations):
            eq = transformation.inverse(eq).normalize()
            steps.append((transformation.inverse_description, eq))

        return steps


def generate_exercise(
    rng: random.Random,
    variable: str = "x",
    min_solution: int = -10,
    max_solution: int = 10,
    num_transformations: int = 4,
    allow_x_on_both_sides: bool = True,
) -> Exercise:
    solution = rng.randint(min_solution, max_solution)

    # Beispiel: Equals(Var("x"), Int(4))
    solution_equation = Equals(Var(variable), Int(solution))

    eq = solution_equation
    transformations: list[Transformation] = []

    for _ in range(num_transformations):
        transformation = make_random_transformation(
            rng=rng,
            variable=variable,
            allow_x_on_both_sides=allow_x_on_both_sides,
        )
        eq = transformation.apply(eq).normalize()
        transformations.append(transformation)

    exercise = Exercise(
        solution_equation=solution_equation,
        task_equation=eq,
        forward_transformations=transformations,
    )

    # Sicherheitscheck: Die verschleierte Gleichung muss dieselbe eindeutige Lösung haben.
    expected = sp.Integer(solution)
    actual = exercise.solution_value(variable)

    if sp.simplify(actual - expected) != 0:
        raise AssertionError(f"Fehlerhafte Aufgabe: erwartet {expected}, erhalten {actual}")

    return exercise


# -----------------------------
# Ausgabe
# -----------------------------

def format_exercise(
    index: int,
    exercise: Exercise,
    variable: str,
    show_generation: bool,
) -> str:
    lines: list[str] = []

    lines.append(f"Aufgabe {index}")
    lines.append("-" * 40)

    if show_generation:
        lines.append("Interne Ursprungslösung:")
        lines.append(f"  {exercise.solution_equation!r}")
        lines.append("")
        lines.append("Verschleierung:")

        eq = exercise.solution_equation
        lines.append(f"  Start: {eq.pretty()}")

        for transformation in exercise.forward_transformations:
            eq = transformation.apply(eq).normalize()
            lines.append(f"  {transformation.description}")
            lines.append(f"  => {eq.pretty()}")

        lines.append("")

    lines.append("Aufgabe:")
    lines.append(f"  Löse: {exercise.task_equation.pretty()}")
    lines.append("")

    lines.append("Lösungsweg:")
    lines.append(f"  {exercise.task_equation.pretty()}")

    for description, eq in exercise.solution_steps():
        lines.append(f"  | {description}")
        lines.append(f"  {eq.pretty()}")

    lines.append("")
    lines.append(f"Lösung: {variable} = {exercise.solution_value(variable)}")
    lines.append("")

    return "\n".join(lines)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generator für zufällige Aufgaben zu Gleichungen mit einer Variable."
    )

    parser.add_argument(
        "-n",
        "--count",
        type=int,
        default=5,
        help="Anzahl der Aufgaben",
    )
    parser.add_argument(
        "-s",
        "--seed",
        type=int,
        default=None,
        help="Seed für reproduzierbare Aufgaben",
    )
    parser.add_argument(
        "-v",
        "--variable",
        default="x",
        help="Name der Variable",
    )
    parser.add_argument(
        "--min-solution",
        type=int,
        default=-10,
        help="Kleinste zufällige Lösung",
    )
    parser.add_argument(
        "--max-solution",
        type=int,
        default=10,
        help="Größte zufällige Lösung",
    )
    parser.add_argument(
        "-t",
        "--transformations",
        type=int,
        default=4,
        help="Anzahl der Verschleierungsschritte",
    )
    parser.add_argument(
        "--no-x-both-sides",
        action="store_true",
        help="Keine Variable auf beide Seiten addieren/subtrahieren",
    )
    parser.add_argument(
        "--show-generation",
        action="store_true",
        help="Zeigt zusätzlich, wie die Aufgabe aus der Lösung erzeugt wurde",
    )

    return parser.parse_args()


def main() -> None:
    args = parse_args()
    rng = random.Random(args.seed)

    if args.min_solution > args.max_solution:
        raise SystemExit("--min-solution darf nicht größer als --max-solution sein.")

    if args.transformations < 1:
        raise SystemExit("--transformations muss mindestens 1 sein.")

    if args.count < 1:
        raise SystemExit("--count muss mindestens 1 sein.")

    for i in range(1, args.count + 1):
        exercise = generate_exercise(
            rng=rng,
            variable=args.variable,
            min_solution=args.min_solution,
            max_solution=args.max_solution,
            num_transformations=args.transformations,
            allow_x_on_both_sides=not args.no_x_both_sides,
        )

        print(format_exercise(i, exercise, args.variable, args.show_generation))


if __name__ == "__main__":
    main()
