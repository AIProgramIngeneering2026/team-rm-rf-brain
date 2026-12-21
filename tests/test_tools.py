import pytest
from src.tools.chat_spike import ChatSpikeDetectorTool
from src.tools.crop import AspectRatioCropTool

def test_chat_spike_valid_params():
    tool = ChatSpikeDetectorTool()
    result = tool.execute({"messages": [(1, True), (2, False)]})
    assert result.success is True
    assert "peaks" in result.data

def test_chat_spike_invalid_params():
    tool = ChatSpikeDetectorTool()
    result = tool.execute({"messages": None})
    assert result.success is False
    assert result.error_code == "invalid_params"
    # Проверяем, что в сообщении есть указание на поле
    assert "messages" in result.error_message.lower()

def test_crop_valid_params():
    tool = AspectRatioCropTool()
    result = tool.execute({"width": 1920, "height": 1080})
    assert result.success is True
    assert result.data["crop"]["w"] == 1080
    assert result.data["crop"]["h"] == 1920

def test_crop_invalid_width():
    tool = AspectRatioCropTool()
    result = tool.execute({"width": -10, "height": 1080})
    assert result.success is False
    assert result.error_code == "invalid_params"
    assert "width" in result.error_message.lower()

def test_crop_invalid_height():
    tool = AspectRatioCropTool()
    result = tool.execute({"width": 1920, "height": 0})
    assert result.success is False
    assert result.error_code == "invalid_params"
    assert "height" in result.error_message.lower()
