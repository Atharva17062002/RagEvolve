from langchain_google_genai import GoogleGenerativeAIEmbeddings
from pydantic import BaseModel

print("Is subclass of BaseModel:", issubclass(GoogleGenerativeAIEmbeddings, BaseModel))

fields = []
try:
    # Pydantic v1
    fields = list(GoogleGenerativeAIEmbeddings.__fields__.keys())
except:
    try:
        # Pydantic v2
        fields = list(GoogleGenerativeAIEmbeddings.model_fields.keys())
    except:
        pass

print("Fields:", fields)

if "google_api_key" in fields:
    print("CONFIRMED: 'google_api_key' is a valid field.")
else:
    print("WARNING: 'google_api_key' is NOT found in fields.")

# Check init signature just in case
import inspect
try:
    sig = inspect.signature(GoogleGenerativeAIEmbeddings.__init__)
    print("Init signature:", sig)
except Exception as e:
    print("Could not get signature:", e)
