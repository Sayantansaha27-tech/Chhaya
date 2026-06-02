import os
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    vertexai=True,
    project=os.environ["GCP_PROJECT_ID"],
    location=os.environ["GCP_LOCATION"],
)

response = client.models.generate_content(
    model="gemini-3.1-pro-preview",
    contents=(
        "In one paragraph (max 60 words), explain why a structured knowledge "
        "graph beats flat vector memory for a personal AI assistant designed "
        "to simulate its user's decision-making style."
    ),
)

print(response.text)
