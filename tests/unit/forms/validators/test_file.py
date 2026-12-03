import io
from types import SimpleNamespace

import pytest
from werkzeug.datastructures import FileStorage
from wtforms.validators import ValidationError

from flask_exts.forms.validators.file import FileSize


class UnreadableStream(io.BytesIO):
    def read(self, *args, **kwargs):
        raise AssertionError("FileSize must not read the file to measure its size")


def make_field(file_storage):
    return SimpleNamespace(data=file_storage, gettext=lambda message: message)


def test_ignores_client_content_length_and_measures_stream():
    """A lying Content-Length must not be trusted.

    A large claimed Content-Length with a small actual body must be accepted
    (the real size is measured), and the stream must not be read to do so.
    """
    upload = FileStorage(
        stream=UnreadableStream(b"small"),
        filename="large.bin",
        content_length=2 * 1024,
    )

    validator = FileSize(max_size=1024)

    validator(None, make_field(upload))  # actual body is 5 bytes, within limit

    assert upload.stream.tell() == 0


def test_rejects_large_body_with_small_content_length():
    """A small claimed Content-Length must not mask a large body."""
    upload = FileStorage(
        stream=io.BytesIO(b"x" * 2048),
        filename="big.bin",
        content_length=1,
    )

    with pytest.raises(ValidationError):
        FileSize(max_size=1024)(None, make_field(upload))

    assert upload.stream.tell() == 0


def test_measures_stream_without_content_length_and_resets_position():
    upload = FileStorage(stream=io.BytesIO(b"12345"), filename="sample.bin")
    upload.stream.seek(2)

    validator = FileSize(max_size=4)

    with pytest.raises(ValidationError):
        validator(None, make_field(upload))

    assert upload.stream.tell() == 0


def test_accepts_file_inside_limits_and_resets_position():
    upload = FileStorage(stream=io.BytesIO(b"1234"), filename="sample.bin")
    upload.stream.seek(3)

    FileSize(min_size=1, max_size=4)(None, make_field(upload))

    assert upload.stream.tell() == 0
