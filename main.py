from generator.console import ConsoleView, GeneratorConsole


def main():
    view = ConsoleView()
    console = GeneratorConsole(view)
    console.run()


if __name__ == "__main__":
    main()
