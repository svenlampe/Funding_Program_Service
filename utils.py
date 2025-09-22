import json
import re
from pydantic import ValidationError

def parse_and_validate_ai_response(raw_text: str, schema_model, max_retries=2, client=None, messages=None, model=None):
    """
    Tries to parse and validate an AI response against a Pydantic model.
    Optionally retries the call if parsing fails. 
    """
    attempt = 0
    while attempt <= max_retries:
        attempt += 1
        match = re.search(r"(\{[\s\S]*\})", raw_text)

        if match:

            try:
                parsed_json = json.loads(match.group(1))
                validated = schema_model(**parsed_json)
                return validated

            except (json.JSONDecodeError, ValidationError) as e:
                if attempt <= max_retries and client and messages and model:
                    messages.append({
                        "role" : "system",
                        "content" : f"The previous response was invalid: {str(e)}. Please output a valid JSON again following the schema exactly."
                        })
                    raw_text = client.chat.completions.create(
                            messages = messages,
                            model = model, 
                            temperature = 0.2
                    ).choices[0].message.content
                    continue


        else:
            raise ValueError("No JSON found in AI response after retries.")

    return None


