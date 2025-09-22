Installation:

1. clone git to your local machine and type the following into your terminal:
2. `cd <path to repository>`
3. `pip install -r requirements.txt`
4. Add your API key to `api_key.example` and remove the `.example`part
5. `uvicorn main:app --host 0.0.0.0 --port 8080`

The service should run now. 
