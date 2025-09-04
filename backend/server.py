from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection with X.509 certificate
mongo_connection_string = os.environ['MONGO_URL']
cert_path = str(ROOT_DIR / 'mongodb-cert.pem')

# Create client with X.509 authentication
client = AsyncIOMotorClient(mongo_connection_string, tlsCertificateKeyFile=cert_path)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Define Contact Model based on the provided data structure
class Contact(BaseModel):
    id: str
    name: str
    email: str
    company: str
    project: str
    message: str
    budget: str
    status: str
    created_at: datetime
    updated_at: datetime

# Add your routes to the router instead of directly to app
@api_router.get("/")
async def root():
    return {"message": "MongoDB Contact Viewer API"}

@api_router.get("/contacts", response_model=List[Contact])
async def get_contacts():
    try:
        contacts = await db.contacts.find().to_list(length=None)
        if not contacts:
            return []
        
        # Transform MongoDB documents to Contact models
        contact_list = []
        for contact in contacts:
            # Remove MongoDB's _id field and use the custom id field
            if '_id' in contact:
                del contact['_id']
            
            # Parse datetime strings if they're in string format
            if isinstance(contact.get('created_at'), str):
                contact['created_at'] = datetime.fromisoformat(contact['created_at'].replace('Z', '+00:00'))
            if isinstance(contact.get('updated_at'), str):
                contact['updated_at'] = datetime.fromisoformat(contact['updated_at'].replace('Z', '+00:00'))
            
            contact_list.append(Contact(**contact))
        
        return contact_list
    except Exception as e:
        logging.error(f"Error fetching contacts: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching contacts: {str(e)}")

@api_router.get("/contacts/{contact_id}", response_model=Contact)
async def get_contact(contact_id: str):
    try:
        contact = await db.contacts.find_one({"id": contact_id})
        if not contact:
            raise HTTPException(status_code=404, detail="Contact not found")
        
        # Remove MongoDB's _id field
        if '_id' in contact:
            del contact['_id']
        
        # Parse datetime strings if they're in string format
        if isinstance(contact.get('created_at'), str):
            contact['created_at'] = datetime.fromisoformat(contact['created_at'].replace('Z', '+00:00'))
        if isinstance(contact.get('updated_at'), str):
            contact['updated_at'] = datetime.fromisoformat(contact['updated_at'].replace('Z', '+00:00'))
        
        return Contact(**contact)
    except HTTPException:
        raise
    except Exception as e:
        logging.error(f"Error fetching contact {contact_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error fetching contact: {str(e)}")

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()