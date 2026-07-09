import time
from langchain_core.messages import BaseMessage

def safe_invoke(llm, messages: list[BaseMessage], max_retries: int = 5):
    """
    Safely invoke the LLM with manual exponential backoff for 429 Resource Exhausted errors.
    This bypasses any issues with Langchain's native retry not catching Google's specific 429 format.
    """
    delay = 5
    for attempt in range(max_retries):
        try:
            return llm.invoke(messages)
        except Exception as e:
            error_str = str(e)
            # Catch 429 rate limits OR server connection drops
            if any(err in error_str for err in ["429", "RESOURCE_EXHAUSTED", "Server disconnected", "503", "502", "500"]):
                if attempt == max_retries - 1:
                    raise e
                print(f"   [API Error] Gemini API error ({error_str[:30]}...). Sleeping for {delay} seconds (Attempt {attempt+1}/{max_retries})...")
                time.sleep(delay)
                delay *= 2  # Exponential backoff
            else:
                raise e
    raise RuntimeError("Failed to invoke LLM after max retries")
