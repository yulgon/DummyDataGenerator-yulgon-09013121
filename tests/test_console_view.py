from generator.console import ConsoleView


def test_show_menu_prints_title_and_numbered_options(capsys):
    view = ConsoleView()
    view.show_menu("메인 메뉴", [(1, "시료 더미 생성"), (2, "주문 더미 생성"), (3, "종료")])
    captured = capsys.readouterr()
    assert "메인 메뉴" in captured.out
    assert "1. 시료 더미 생성" in captured.out
    assert "3. 종료" in captured.out


def test_show_message_prints_the_message(capsys):
    view = ConsoleView()
    view.show_message("hello")
    captured = capsys.readouterr()
    assert "hello" in captured.out
