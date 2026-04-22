print("🔥 FINAL BACKEND RUNNING")

from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy import create_engine, Column, Integer, String, Text
from sqlalchemy.orm import sessionmaker, declarative_base

# APP
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# DATABASE
DATABASE_URL = "sqlite:///./medical.db"
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()

# MODELS
class Patient(Base):
    __tablename__ = "patients"
    id = Column(Integer, primary_key=True)
    name = Column(String)
    age = Column(String)
    height = Column(String)
    weight = Column(String)

class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True)
    patient_id = Column(Integer)
    role = Column(String)   # user / bot
    content = Column(Text)

Base.metadata.create_all(bind=engine)

# SCHEMAS
class PatientCreate(BaseModel):
    name: str
    age: str
    height: str
    weight: str

class ChatRequest(BaseModel):
    patient_id: int
    message: str

# ROUTES

@app.get("/")
def root():
    return {"status": "Backend working"}

# PATIENTS

@app.post("/patients")
def create_patient(data: PatientCreate):
    db = SessionLocal()
    patient = Patient(**data.dict())
    db.add(patient)
    db.commit()
    db.refresh(patient)
    return {"id": patient.id}

@app.get("/patients")
def get_patients():
    db = SessionLocal()
    return db.query(Patient).all()

# CHAT SAVE + REPLY

@app.post("/chat")
def chat(req: ChatRequest):
    db = SessionLocal()

    user_input = req.message.lower()

    # 🔥 SMART RESPONSE ENGINE (NO AI API = NO BREAK RISK)
    if "headache" in user_input:
        reply = """I understand you're experiencing a headache.

Possible Causes:
- Stress or tension
- Dehydration
- Sinus pressure or infection

Home Care Suggestions:
- Drink plenty of water
- Take rest and avoid screen strain
- Use mild pain relief if necessary

When to See a Doctor:
- Headache is severe or sudden
- Lasts more than 2 days
- Accompanied by fever or vision issues

If symptoms become severe or persist, please consult a nearby doctor.
"""

    elif "fever" in user_input:
        reply = """I understand you're experiencing fever.

Possible Causes:
- Viral infection
- Bacterial infection
- Body inflammation

Home Care Suggestions:
- Stay hydrated
- Take proper rest
- Use paracetamol if needed

When to See a Doctor:
- Fever above 102°F
- Lasts more than 2–3 days
- Severe weakness or chills

If symptoms become severe or persist, please consult a nearby doctor.
"""

    elif "cough" in user_input:
        reply = """I understand you're experiencing cough.

Possible Causes:
- Cold or viral infection
- Throat irritation
- Allergies

Home Care Suggestions:
- Drink warm fluids
- Use steam inhalation
- Avoid cold foods

When to See a Doctor:
- Cough lasts more than 1 week
- Chest pain occurs
- Difficulty breathing

If symptoms become severe or persist, please consult a nearby doctor.
"""

    else:
        reply = """I'm here to help with your symptoms.

Possible Causes:
- Could be related to general health issues
- Infection or lifestyle factors

Home Care Suggestions:
- Stay hydrated
- Get enough rest
- Maintain a healthy routine

When to See a Doctor:
- Symptoms worsen
- No improvement over time

If symptoms become severe or persist, please consult a nearby doctor.
"""

    # ✅ SAVE USER MESSAGE (UNCHANGED)
    db.add(Message(
        patient_id=req.patient_id,
        role="user",
        content=req.message
    ))

    # ✅ SAVE BOT MESSAGE (UNCHANGED)
    db.add(Message(
        patient_id=req.patient_id,
        role="bot",
        content=reply
    ))

    db.commit()

    return {"reply": reply}

    # SAVE USER MESSAGE
    db.add(Message(
        patient_id=req.patient_id,
        role="user",
        content=req.message
    ))

    # SAVE BOT MESSAGE
    db.add(Message(
        patient_id=req.patient_id,
        role="bot",
        content=reply
    ))

    db.commit()

    return {"reply": reply}

# LOAD CHAT HISTORY

@app.get("/chat/{patient_id}")
def get_chat(patient_id: int):
    db = SessionLocal()
    msgs = db.query(Message).filter(Message.patient_id == patient_id).all()

    return [
        {"role": m.role, "content": m.content}
        for m in msgs
    ]