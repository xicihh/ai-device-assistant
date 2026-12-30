import os

from dotenv import load_dotenv

# 加载 .env，默认找当前目录下的 .env
load_dotenv()

api_key = os.getenv("ARK_API_KEY", "").strip()
print("raw key:", repr(api_key))
print("key length:", len(api_key))

for idx, ch in enumerate(api_key):
    if ord(ch) > 127:
        print(f"⚠️ 非ASCII字符：pos {idx}, char={repr(ch)}")
