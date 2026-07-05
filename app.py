from dotenv import load_dotenv
from groq import Groq
import os

# Load environment variables
load_dotenv()

# Get Groq API Key
api_key = os.getenv("GROQ_API_KEY")

# Create Groq client
client = Groq(api_key=api_key)

# Ask a question
response = client.chat.completions.create(
    model="llama-3.3-70b-versatile",
    messages=[
        {
            "role": "user",
            "content": "Hello! Tell me about yourself."
        }
    ]
)

# Print the answer
print(response.choices[0].message.content)