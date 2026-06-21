"""
AI 翻译服务：使用 LLM 将学术英文翻译为简体中文。
"""

from __future__ import annotations

import logging

from app.services.llm import call_llm

logger = logging.getLogger(__name__)

TRANSLATE_SYSTEM_PROMPT = """你是一个专业的学术翻译。将英文文本翻译成简体中文。
要求：
- 保持学术风格，专业术语准确
- 中文流畅自然，符合学术写作规范
- 只返回翻译结果，不要任何解释
- 保持原文的格式（markdown、列表等）"""


async def translate_to_chinese(text: str, *, timeout_s: int = 20) -> str:
    """将英文文本翻译为简体中文。短文本或纯中文直接返回。"""
    if not text or not text.strip():
        return text

    # 如果文本已经是中文为主（中文占比 > 50%），直接返回
    chinese_chars = sum(1 for c in text if '一' <= c <= '鿿')
    total_chars = sum(1 for c in text if c.isalpha() or '一' <= c <= '鿿')
    if total_chars > 0 and chinese_chars / max(total_chars, 1) > 0.5:
        return text

    # 短文本不需要翻译（< 20 chars）
    if len(text.strip()) < 20:
        return text

    try:
        result = await call_llm(
            system=TRANSLATE_SYSTEM_PROMPT,
            prompt=f"请将以下学术文本翻译成简体中文：\n\n{text}",
            temperature=0.1,
            max_tokens=2048,
            extract_json=False,
            timeout_s=timeout_s,
        )
        translated = result.content.strip() if result.content else text
        # 中文翻译通常比英文原文短 30-50%（中文信息密度更高），用中文字符占比判断质量
        ch_chars = sum(1 for c in translated if '一' <= c <= '鿿')
        if len(translated) > 0 and ch_chars / len(translated) < 0.1:
            logger.warning("Translation may have failed (low Chinese ratio: %.1f%%)", ch_chars / len(translated) * 100)
            return text
        return translated
    except Exception as e:
        logger.warning("Translation failed: %s", e)
        return text
