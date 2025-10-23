import os
from dotenv import load_dotenv
from openai import AsyncClient
from .texts import IMAGE_PROMPT, TEXT_PROMT

load_dotenv(override=True)

image_client = AsyncClient(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("AI_IMAGE_TOKEN"),
)

text_client = AsyncClient(
    base_url='https://openrouter.ai/api/v1',
    api_key=os.getenv("AI_TEXT_TOKEN")
)



async def photo_recognition( * , 
    file_url: str, 
    task_name: str, 
    task_description: str, 
    goal: str = None,
    age: int,
    weight: float,

    ) -> str:
    try:
        formated_promt = IMAGE_PROMPT.format(
            task_name=task_name,
            task_description=task_description,
            goal=goal or "цель не указана",
            age=age or "возраст не указан",
            weight=weight or "вес не указан",
        )
        completion = await image_client.chat.completions.create(
            model="google/gemini-2.5-flash-image-preview",
            messages=[
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": formated_promt},
                        {"type": "image_url", "image_url": {"url": file_url}},
                    ],
                }
            ],
        )

        return completion.choices[0].message.content.strip()

    except Exception as ex:
        print(f"ERROR: {ex}")
        return "False"

async def text_recognition(*, task_name: str, task_description: str, user_text: str) -> str:

    formated_prompt = TEXT_PROMT.format(
        task_name=task_name,
        task_description=task_description,
        user_text=user_text,
        
    )

    try:
        completion = await text_client.chat.completions.create(
            model="google/gemini-2.5-flash-preview-09-2025",
            messages=[
                {
                    "role":"user",
                    "content":[
                        {"type":"text", "text":formated_prompt},
                    ]
                }
            ]
        )
        return completion.choices[0].message.content.strip()
    
    except Exception as ex:
        print(f"ERROR : {ex}")
        return "False"
    
