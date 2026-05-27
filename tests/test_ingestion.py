from app.utils.file_utils import get_file_type, sha256_bytes
from app.utils.text_utils import clean_text, text_preview
from app.utils.token_utils import estimate_token_count


def test_file_type_normalization():
    assert get_file_type("policy.PDF") == "pdf"
    assert get_file_type("notes.markdown") == "md"
    assert get_file_type("page.htm") == "html"


def test_hash_and_text_utilities():
    assert sha256_bytes(b"hello") == sha256_bytes(b"hello")
    assert clean_text("A   B\n\n\nC") == "A B\n\nC"
    assert text_preview("hello world", limit=5) == "hello"
    assert estimate_token_count("abcd") == 1
