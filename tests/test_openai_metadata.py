from pathlib import Path


def test_openai_yaml_is_utf8_with_expected_chinese_metadata():
    path = Path(__file__).parents[1] / "agents" / "openai.yaml"
    text = path.read_bytes().decode("utf-8")
    assert 'display_name: "科普图书插图"' in text
    assert "为科普图书规划试稿批量生成" in text
