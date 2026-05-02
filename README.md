This program has been vibe-coded using the following prompt and ChatGPT.

> Erstelle mir ein Python-Script, dass zufällige Aufgaben zum Thema „Gleichungen mit einer Variable“ > generiert. Das Script soll wie folgt vorgehen:
> 
> - Generiere zufällig eine Lösung, z. B. „x = 4“.
> - Repräsentiere diese Lösung mithilfe einer Datenstruktur (z. B. `Equals(Var("x"), Int(4))`).
> - Erweitere die Klassenhierarchie um Funktionalitäten zum Durchführen von Äquivalenzumformungen.
> - Führe zufällig generierte Äquivalenzumformungen durch, um die Lösung „zu verschleiern“. Die > Umformungen sollten ohne Taschenrechner im Kopf durchführbar bzw. auch umkehrbar sein.
> - Greife gerne auf eine existierende Bibliothek zurück (z. B. `sympy`), falls das einfacher ist.
> 
> Generiere dann das Script, sodass man mehrere Aufgaben, am besten inkl. Lösungsweg und Lösung erstellen lassen kann.

## Prerequisites

- [`uv`](https://docs.astral.sh/uv/)

## Executing the Program

```sh
uv run main.py
```
