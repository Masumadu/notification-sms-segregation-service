class MockResponse:
    def __init__(self, status_code=200, json=None, text="", content=b""):
        self.status_code = status_code
        self._json = json
        self._text = text
        self._content = content

    def json(self):
        return self._json

    @property
    def text(self):
        return self._text

    @property
    def content(self):
        return self._content


class MockSideEffects:
    # noinspection PyMethodMayBeStatic
    def mock_decode_token(self, id: str):
        return {"id": id, "preferred_username": id}
