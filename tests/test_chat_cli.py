from scripts import chat


def test_chat_reuses_app_until_exit(monkeypatch, capsys):
    questions = iter(["What is the warranty period?", "quit"])

    class FakeApp:
        def __init__(self):
            self.questions = []

        def ask(self, question):
            self.questions.append(question)
            return type("Response", (), {"answer": "12 months."})()

    app = FakeApp()
    monkeypatch.setattr(chat, "LLMApp", lambda: app)
    monkeypatch.setattr("builtins.input", lambda _: next(questions))

    chat.main()

    assert app.questions == ["What is the warranty period?"]
    assert "Bot: 12 months." in capsys.readouterr().out
