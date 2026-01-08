import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = "8570308790:AAF-J5LXACx7HWD3D-hYNJAxJVm3v4b334k"
ADMIN_TELEGRAM_ID = "7939712752"
ADMIN_CHAT_ID = None

# الكوكيز الجديدة (تم التحديث 30-12-2025 21:17)
COOKIE_STRING = "languageCode=ar_IQ; PHPSESSID_3a07edcde6f57a008f3251235df79776a424dd7623e40d4250e37e4f1f15fadf=f938e56fdee08c821e7a9907784d3a1e; __cf_bm=yOChR_HG6nLR8GFTsKqPUqg7oVDoy0UiVBQN06169Z8-1767122047-1.0.1.1-m9H1HyQzEJzepg9Je_loQC5CvBdVBCLDX2XFam2OastPyaWgP.g9qoIWmJ5jZC1b4b43W0QixrcMsKnDuomHO5Xm5HbzN2ORRgjggLr2ybc; cf_clearance=l6g5Ddn_eHtO0DY2IY3GgGRr0M7woP63JzqDUJoDRx0-1767122096-1.2.1.1-xl0YVXR_4YRLDjiKHuv29zMdyjS0CWXMOnjQAzn0yxH82VKf_3jPP1YAEcwOmYeGRY9wyk6Ob4FqpdEzysSdEEMzbeMOcZJjI_MrK8WnUsuwKpyTFGlmgEARe4_lRkkOIareLPM2FYI8FUrPuQwNFAZtIxIwQsnKsIDMuiLvNPCK2RfrfrQaJGcCkF_I1b0QgrQVk_DeEsC0tLGFP1trynS58TZUvQgNkobdQR8fx4Y"

def validate_tokens():
    """Validate that required tokens are set"""
    if not TOKEN:
        raise ValueError("Telegram bot token is not set in config.telegram.TOKEN")
    
    if not COOKIE_STRING:
        raise ValueError("Cookie string is not set in config.telegram.COOKIE_STRING")
    
    return True