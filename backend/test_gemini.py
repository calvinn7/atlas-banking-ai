import asyncio
from config import settings
from langchain_google_genai import ChatGoogleGenerativeAI

async def test_gemini():
    print("Testing Gemini connection...")
    try:
        llm = ChatGoogleGenerativeAI(
            model=settings.GEMINI_MODEL,
            google_api_key=settings.GOOGLE_API_KEY,
            temperature=0.3,
        )
        response = await llm.ainvoke("Say the word 'Hello'")
        print("Response received:", response.content)
    except Exception as e:
        print("Error during Gemini test:", type(e).__name__, str(e))

if __name__ == "__main__":
    asyncio.run(test_gemini())
