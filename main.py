import configparser
import urllib
from datetime import time, datetime
#from apscheduler.schedulers.asyncio import AsyncIOScheduler
#from apscheduler.jobstores.memory import MemoryJobStore
import uvicorn
from bs4 import BeautifulSoup
#from db.db_sqlite import DatabaseSQLite
from fastapi import FastAPI, HTTPException, requests
from pydantic import BaseModel, RootModel
from openai import OpenAI
from classes import Funding_request, BuildingFile, AIResponse
from utils import parse_and_validate_ai_response
from typing import Dict, Any
import json
import logging
import log_manager
import re

app = FastAPI()

ai_models = [
    "meta-llama-3.1-8b-instruct",
    "openai-gpt-oss-120b",
    "gemma-3-27b-it",
    "qwen3-32b",
    "qwen3-30b-a3b-thinking-2507",
    "qwen3-235b-a22b",
    "llama-3.3-70b-instruct",
    "qwen2.5-vl-72b-instruct",
    "medgemma-27b-it",
    "qwq-32b",
    "deepseek-r1",
    "deepseek-r1-distill-llama-70b",
    "mistral-large-instruct",
    "qwen2.5-coder-32b-instruct",
    "internvl2.5-8b",
    "teuken-7b-instruct-research",
    "codestral-22b",
    "llama-3.1-sauerkrautlm-70b-instruct",
    "meta-llama-3.1-8b-rag"
]



def get_api_key():
    config = configparser.ConfigParser()
    config.read('api_key')
    return {
        "api_key": config["llm"]["api_key"],
        "base_url": config["llm"]["base_url"]
    }

def get_sql_credentials():
    config = configparser.ConfigParser()
    config.read('api_key')
    return {
        "user": config["sql"]["user"],
        "password": config["sql"]["password"]
    }


def process_building_file(building_data: Dict[str, Any]) -> Dict[str, Any]:
    client = OpenAI(
        api_key = get_api_key()["api_key"],
        base_url = get_api_key()["base_url"]
    )
    model = ai_models[9]
    messages = [
        {
            "role": "system",
            "content": """
You are an expert in German building renovation subsidies.

Your job is to:
1. Suggest suitable funding programs for the provided renovation measures.
2. Output your answer in **exactly this JSON structure** (and nothing else):

{
  "structured_output": {
    "funding_programs": [
      {
        "program": "string - name of the program",
        "measures": ["list", "of", "measures"]
      }
    ]
  },
  "summary": "string - natural language explanation of the recommendations"
}

Rules:
- Always return a valid JSON object, no Markdown, no additional commentary.
- Do not include any text before or after the JSON.
- If you have no recommendations, return an empty list for funding_programs.
"""
        },
        {
            "role": "user",
            "content": json.dumps(building_data)
        }
    ]
    
    chat_completion = client.chat.completions.create(
            messages = messages,
            model = model,
            temperature = 0.3
    )
    assistant_text = chat_completion.choices[0].message.content

    validated = parse_and_validate_ai_response(
            assistant_text,
            AIResponse,
            max_retries = 2,
            client = client,
            messages = messages,
            model = model
    )

    categories = [p.program for p in validated.structured_output.funding_programs]
    recommendations = [p.measures for p in validated.structured_output.funding_programs]
    summary = validated.summary

    return {
        "status": "processed",
        "categories_found": categories,
        "recommendations": recommendations,
        "summary": summary
    }   

@app.get("/")
def root():
    return """
        No service here. Use Endpoints:
            1. /process-building-file
            2. /chat_request
        """

@app.post("/process-building-file")
async def process_file(building_file: BuildingFile):
    try:
        building_data = building_file.model_dump() if hasattr(building_file, "model_dump") else building_file.root
        if isinstance(building_data, str):
            building_data = json.loads(building_data)

        result = process_building_file(building_data)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail = str(e))



@app.post("/chat_request")
async def chat_request(c_request: Chat_request):
    client = OpenAI(
        api_key=get_api_key()["api_key"],
        base_url=get_api_key()["base_url"]
    )
    model = c_request.model
    request = c_request.request
    chat_completion = client.chat.completions.create(
        messages = [
            {
                "role": "system",
                "content": "You are an helpful assistant"
            }, {
                "role": "user",
                "content": request
            }],
        model = ai_models[c_request.model],
        temperature = c_request.temperature,
    )
    return {"request":request, "model": model, "answer": chat_completion.choices[0].message.content}

# @scheduler.scheduled_job('cron', day_of_week='mon-sun', hour=12, minute=35, second=0)
# def scheduled_job_3():
#     pass
#
# @app.on_event("startup")
# async def startup_event():
#     scheduler.start()
#
# @app.on_event("shutdown")
# async def shutdown_event():
#     scheduler.shutdown()



if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
