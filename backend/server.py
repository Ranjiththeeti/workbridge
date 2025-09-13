from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
from passlib.context import CryptContext
from datetime import datetime, timedelta, timezone
import jwt
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, EmailStr
from typing import List, Optional, Dict, Any
import uuid
from enum import Enum


ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Security
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()
SECRET_KEY = "workbridge_secret_key_2024"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Create the main app without a prefix
app = FastAPI(title="WorkBridge API", version="1.0.0")

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Enums
class SkillType(str, Enum):
    PAINTING = "painting"
    PLUMBING = "plumbing" 
    CLEANING = "cleaning"
    TUTORING = "tutoring"
    CARPENTRY = "carpentry"
    ELECTRICAL = "electrical"
    GARDENING = "gardening"
    COOKING = "cooking"

class UserType(str, Enum):
    WORKER = "worker"
    CUSTOMER = "customer"

class QuizLanguage(str, Enum):
    ENGLISH = "english"
    TELUGU = "telugu"

# Models
class User(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    email: EmailStr
    phone: str
    user_type: UserType
    is_active: bool = True
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    phone: str
    password: str
    user_type: UserType

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class Worker(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    skills: List[SkillType]
    is_verified: bool = False
    profile_photo: Optional[str] = None
    rating: float = 0.0
    total_ratings: int = 0
    completed_works: int = 0
    quiz_attempts: Dict[str, int] = Field(default_factory=dict)  # skill -> attempts
    verified_skills: List[SkillType] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class WorkerCreate(BaseModel):
    skills: List[SkillType]
    profile_photo: Optional[str] = None

class Customer(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    user_id: str
    address: str
    rating: float = 0.0
    total_ratings: int = 0
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CustomerCreate(BaseModel):
    address: str

class QuizQuestion(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    skill: SkillType
    question_en: str
    question_te: str
    options_en: List[str]
    options_te: List[str]
    correct_answer: int  # index of correct option (0-3)

class QuizAttempt(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    worker_id: str
    skill: SkillType
    questions: List[str]  # question ids
    answers: List[int]    # user's answers
    score: int
    passed: bool
    language: QuizLanguage
    attempted_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class QuizSubmission(BaseModel):
    skill: SkillType
    answers: List[int]
    language: QuizLanguage

class Token(BaseModel):
    access_token: str
    token_type: str

# Utility functions
def get_password_hash(password):
    return pwd_context.hash(password)

def verify_password(plain_password, hashed_password):
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta
    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        token = credentials.credentials
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = await db.users.find_one({"id": user_id})
    if user is None:
        raise HTTPException(status_code=401, detail="User not found")
    return User(**user)

# Initialize quiz questions
async def init_quiz_questions():
    existing_count = await db.quiz_questions.count_documents({})
    if existing_count > 0:
        return
        
    quiz_questions = [
        # Painting questions
        QuizQuestion(
            skill=SkillType.PAINTING,
            question_en="What primer should be used before painting on wood?",
            question_te="చెక్క మీద పెయింట్ చేసే ముందు ఏ ప్రైమర్ వాడాలి?",
            options_en=["Water-based primer", "Oil-based primer", "No primer needed", "Any primer"],
            options_te=["నీటి ఆధారిత ప్రైమర్", "నూనె ఆధారిత ప్రైమర్", "ప్రైమర్ అవసరం లేదు", "ఏదైనా ప్రైమర్"],
            correct_answer=1
        ),
        QuizQuestion(
            skill=SkillType.PAINTING,
            question_en="How many coats of paint are typically needed for good coverage?",
            question_te="మంచి కవరేజ్ కోసం సాధారణంగా ఎన్ని కోట్లు పెయింట్ చేయాలి?",
            options_en=["1 coat", "2 coats", "3 coats", "4 coats"],
            options_te=["1 కోట్", "2 కోట్లు", "3 కోట్లు", "4 కోట్లు"],
            correct_answer=1
        ),
        QuizQuestion(
            skill=SkillType.PAINTING,
            question_en="What tool is best for painting walls evenly?",
            question_te="గోడలను సమానంగా పెయింట్ చేయడానికి ఏ టూల్ ఉత్తమం?",
            options_en=["Brush only", "Roller", "Spray gun", "Sponge"],
            options_te=["బ్రష్ మాత్రమే", "రోలర్", "స్ప్రే గన్", "స్పంజ్"],
            correct_answer=1
        ),
        QuizQuestion(
            skill=SkillType.PAINTING,
            question_en="What should you do before applying paint to a wall?",
            question_te="గోడకు పెయింట్ వేసే ముందు ఏమి చేయాలి?",
            options_en=["Paint directly", "Clean and sand", "Apply water", "Use thick paint"],
            options_te=["నేరుగా పెయింట్ చేయండి", "శుభ్రం చేసి ఇసుక రాయండి", "నీరు వేయండి", "మందపాటి పెయింట్ వాడండి"],
            correct_answer=1
        ),
        QuizQuestion(
            skill=SkillType.PAINTING,
            question_en="Which paint finish is best for high-traffic areas?",
            question_te="ఎక్కువ రాకపోకలు ఉన్న ప్రాంతాలకు ఏ పెయింట్ ఫినిష్ ఉత్తమం?",
            options_en=["Flat/Matte", "Semi-gloss", "High-gloss", "Textured"],
            options_te=["ఫ్లాట్/మాట్", "సెమీ-గ్లాస్", "హై-గ్లాస్", "టెక్చర్డ్"],
            correct_answer=1
        ),
        # Plumbing questions
        QuizQuestion(
            skill=SkillType.PLUMBING,
            question_en="What tool is used to remove pipe blockages?",
            question_te="పైప్ బ్లాకేజ్ తొలగించడానికి ఏ టూల్ వాడతారు?",
            options_en=["Hammer", "Plunger", "Screwdriver", "Drill"],
            options_te=["సుత్తి", "ప్లంజర్", "స్క్రూ డ్రైవర్", "డ్రిల్"],
            correct_answer=1
        ),
        QuizQuestion(
            skill=SkillType.PLUMBING,
            question_en="What should you do first when fixing a leaky faucet?",
            question_te="కొట్టే కుళాయిని బాగు చేసేటప్పుడు మొదట ఏమి చేయాలి?",
            options_en=["Replace the faucet", "Turn off water supply", "Apply sealant", "Call a professional"],
            options_te=["కుళాయిని మార్చాలి", "నీటి సరఫరాను ఆపాలి", "సీలెంట్ వేయాలి", "నిపుణుడిని పిలవాలి"],
            correct_answer=1
        ),
        QuizQuestion(
            skill=SkillType.PLUMBING,
            question_en="What type of pipe is commonly used for water supply?",
            question_te="నీటి సరఫరా కోసం సాధారణంగా ఏ రకమైన పైప్ వాడతారు?",
            options_en=["PVC pipe", "Copper pipe", "Iron pipe", "All of the above"],
            options_te=["PVC పైప్", "రాగి పైప్", "ఇనుప పైప్", "పైవన్నీ"],
            correct_answer=3
        ),
        QuizQuestion(
            skill=SkillType.PLUMBING,
            question_en="What causes most toilet blockages?",
            question_te="చాలా టాయిలెట్ బ్లాకేజీలకు కారణం ఏమిటి?",
            options_en=["Too much water", "Foreign objects", "Old toilet", "High pressure"],
            options_te=["ఎక్కువ నీరు", "అన్య వస్తువులు", "పాత టాయిలెట్", "అధిక ఒత్తిడి"],
            correct_answer=1
        ),
        QuizQuestion(
            skill=SkillType.PLUMBING,
            question_en="How often should you check for leaks in plumbing?",
            question_te="ప్లంబింగ్‌లో లీకేజీల కోసం ఎంత తరచుగా తనిఖీ చేయాలి?",
            options_en=["Once a year", "Monthly", "Weekly", "Daily"],
            options_te=["సంవత్సరానికి ఒకసారి", "నెలవారీ", "వారానికి ఒకసారి", "ప్రతిరోజు"],
            correct_answer=1
        ),
        # Cleaning questions
        QuizQuestion(
            skill=SkillType.CLEANING,
            question_en="Which cleaning agent is best for removing grease?",
            question_te="గ్రీస్ తొలగించడానికి ఏ క్లీనింగ్ ఏజెంట్ ఉత్తమం?",
            options_en=["Water only", "Dish soap", "Vinegar", "Baking soda"],
            options_te=["నీరు మాత్రమే", "డిష్ సోప్", "వినిగర్", "బేకింగ్ సోడా"],
            correct_answer=1
        ),
        QuizQuestion(
            skill=SkillType.CLEANING,
            question_en="How often should you clean bathroom tiles?",
            question_te="బాత్రూమ్ టైల్స్ ఎంత తరచుగా శుభ్రం చేయాలి?",
            options_en=["Once a month", "Once a week", "Daily", "Once a year"],
            options_te=["నెలకొకసారి", "వారానికి ఒకసారి", "ప్రతిరోజు", "సంవత్సరానికి ఒకసారి"],
            correct_answer=1
        ),
        QuizQuestion(
            skill=SkillType.CLEANING,
            question_en="What is the best way to clean glass surfaces?",
            question_te="గాజు ఉపరితలాలను శుభ్రం చేయడానికి ఉత్తమ మార్గం ఏమిటి?",
            options_en=["Paper towels", "Microfiber cloth", "Cotton cloth", "Newspaper"],
            options_te=["పేపర్ టవల్స్", "మైక్రోఫైబర్ క్లాత్", "కాటన్ క్లాత్", "వార్తాపత్రిక"],
            correct_answer=1
        ),
        QuizQuestion(
            skill=SkillType.CLEANING,
            question_en="What should you use to disinfect surfaces?",
            question_te="ఉపరితలాలను డిసిన్‌ఫెక్ట్ చేయడానికి ఏమి వాడాలి?",
            options_en=["Plain water", "Alcohol-based cleaner", "Soap water", "Oil"],
            options_te=["సాధారణ నీరు", "ఆల్కహాల్ ఆధారిత క్లీనర్", "సబ్బు నీరు", "నూనె"],
            correct_answer=1
        ),
        QuizQuestion(
            skill=SkillType.CLEANING,
            question_en="Which direction should you clean floors?",
            question_te="అంతస్తులను ఏ దిశలో శుభ్రం చేయాలి?",
            options_en=["Circular motions", "Back and forth", "One direction", "Random"],
            options_te=["వృత్తాకార కదలికలు", "ముందుకు వెనుకకు", "ఒక దిశలో", "యాదృచ్ఛికంగా"],
            correct_answer=2
        ),
        # Tutoring questions
        QuizQuestion(
            skill=SkillType.TUTORING,
            question_en="What is the most effective way to explain a difficult concept?",
            question_te="కష్టమైన విషయాన్ని వివరించే అత్యంత ప్రభావవంతమైన మార్గం ఏమిటి?",
            options_en=["Repeat the same explanation", "Use examples and analogies", "Speak louder", "Write more notes"],
            options_te=["అదే వివరణను పునరావృతం చేయడం", "ఉదాహరణలు మరియు సారూప్యతలను ఉపయోగించడం", "బిగ్గరగా మాట్లాడటం", "ఎక్కువ నోట్స్ రాయడం"],
            correct_answer=1
        ),
        QuizQuestion(
            skill=SkillType.TUTORING,
            question_en="How should you handle a student who is not paying attention?",
            question_te="దృష్టి పెట్టని విద్యార్థిని ఎలా హ్యాండిల్ చేయాలి?",
            options_en=["Ignore them", "Engage them with questions", "Send them away", "Get angry"],
            options_te=["వారిని పట్టించుకోవద్దు", "ప్రశ్నలతో వారిని నిమగ్నం చేయండి", "వారిని దూరంగా పంపండి", "కోపం తెచ్చుకోండి"],
            correct_answer=1
        ),
        QuizQuestion(
            skill=SkillType.TUTORING,
            question_en="What is the ideal duration for a tutoring session?",
            question_te="ట్యూటరింగ్ సెషన్ కోసం ఆదర్శ వ్యవధి ఎంత?",
            options_en=["30 minutes", "1 hour", "2 hours", "3 hours"],
            options_te=["30 నిమిషాలు", "1 గంట", "2 గంటలు", "3 గంటలు"],
            correct_answer=1
        ),
        QuizQuestion(
            skill=SkillType.TUTORING,
            question_en="How do you know if a student understands the lesson?",
            question_te="విద్యార్థి పాఠాన్ని అర్థం చేసుకున్నాడో లేదో ఎలా తెలుసుకోవాలి?",
            options_en=["They stay quiet", "They ask questions", "They look sleepy", "They take notes"],
            options_te=["వారు మౌనంగా ఉంటారు", "వారు ప్రశ్నలు అడుగుతారు", "వారు నిద్రలేకుండా కనిపిస్తారు", "వారు నోట్స్ తీసుకుంటారు"],
            correct_answer=1
        ),
        QuizQuestion(
            skill=SkillType.TUTORING,
            question_en="What should you do at the end of each tutoring session?",
            question_te="ప్రతి ట్యూటరింగ్ సెషన్ చివరిలో ఏమి చేయాలి?",
            options_en=["Leave immediately", "Review what was learned", "Give homework", "Collect payment"],
            options_te=["వెంటనే వెళ్లిపోవాలి", "నేర్చుకున్నది పునరావలోకనం చేయాలి", "హోంవర్క్ ఇవ్వాలి", "చెల్లింపు వసూలు చేయాలి"],
            correct_answer=1
        )
    ]
    
    for question in quiz_questions:
        await db.quiz_questions.insert_one(question.dict())

# Routes
@api_router.post("/auth/register", response_model=Token)
async def register(user_data: UserCreate):
    # Check if user already exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(status_code=400, detail="Email already registered")
    
    existing_phone = await db.users.find_one({"phone": user_data.phone})
    if existing_phone:
        raise HTTPException(status_code=400, detail="Phone number already registered")
    
    # Create user
    hashed_password = get_password_hash(user_data.password)
    user = User(
        name=user_data.name,
        email=user_data.email,
        phone=user_data.phone,
        user_type=user_data.user_type
    )
    
    user_dict = user.dict()
    user_dict["password"] = hashed_password
    
    await db.users.insert_one(user_dict)
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.id}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@api_router.post("/auth/login", response_model=Token)
async def login(user_data: UserLogin):
    user = await db.users.find_one({"email": user_data.email})
    if not user or not verify_password(user_data.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user["id"]}, expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@api_router.post("/worker/profile")
async def create_worker_profile(
    worker_data: WorkerCreate,
    current_user: User = Depends(get_current_user)
):
    if current_user.user_type != UserType.WORKER:
        raise HTTPException(status_code=400, detail="Only workers can create worker profiles")
    
    # Check if worker profile already exists
    existing_worker = await db.workers.find_one({"user_id": current_user.id})
    if existing_worker:
        raise HTTPException(status_code=400, detail="Worker profile already exists")
    
    worker = Worker(
        user_id=current_user.id,
        skills=worker_data.skills,
        profile_photo=worker_data.profile_photo
    )
    
    await db.workers.insert_one(worker.dict())
    return {"message": "Worker profile created successfully"}

@api_router.get("/worker/profile")
async def get_worker_profile(current_user: User = Depends(get_current_user)):
    if current_user.user_type != UserType.WORKER:
        raise HTTPException(status_code=400, detail="Only workers can access worker profiles")
    
    worker = await db.workers.find_one({"user_id": current_user.id})
    if not worker:
        raise HTTPException(status_code=404, detail="Worker profile not found")
    
    return {**Worker(**worker).dict(), "user": current_user.dict()}

@api_router.get("/quiz/{skill}")
async def get_quiz_questions(skill: SkillType, language: QuizLanguage = QuizLanguage.ENGLISH):
    questions = await db.quiz_questions.find({"skill": skill}).to_list(5)
    if not questions:
        raise HTTPException(status_code=404, detail="No questions found for this skill")
    
    formatted_questions = []
    for q in questions:
        question_data = {
            "id": q["id"],
            "question": q[f"question_{language.value[:2]}"],
            "options": q[f"options_{language.value[:2]}"]
        }
        formatted_questions.append(question_data)
    
    return {"questions": formatted_questions}

@api_router.post("/quiz/submit")
async def submit_quiz(
    submission: QuizSubmission,
    current_user: User = Depends(get_current_user)
):
    if current_user.user_type != UserType.WORKER:
        raise HTTPException(status_code=400, detail="Only workers can take quizzes")
    
    worker = await db.workers.find_one({"user_id": current_user.id})
    if not worker:
        raise HTTPException(status_code=404, detail="Worker profile not found")
    
    # Get quiz questions
    questions = await db.quiz_questions.find({"skill": submission.skill}).to_list(5)
    if len(questions) != len(submission.answers):
        raise HTTPException(status_code=400, detail="Invalid number of answers")
    
    # Calculate score
    score = 0
    question_ids = []
    for i, question in enumerate(questions):
        question_ids.append(question["id"])
        if i < len(submission.answers) and submission.answers[i] == question["correct_answer"]:
            score += 1
    
    passed = score >= len(questions) // 2 + 1  # Need more than half correct to pass
    
    # Create quiz attempt
    attempt = QuizAttempt(
        worker_id=worker["id"],
        skill=submission.skill,
        questions=question_ids,
        answers=submission.answers,
        score=score,
        passed=passed,
        language=submission.language
    )
    
    await db.quiz_attempts.insert_one(attempt.dict())
    
    # Update worker verification status
    if passed:
        verified_skills = worker.get("verified_skills", [])
        if submission.skill not in verified_skills:
            verified_skills.append(submission.skill)
            await db.workers.update_one(
                {"user_id": current_user.id},
                {"$set": {"verified_skills": verified_skills, "is_verified": len(verified_skills) > 0}}
            )
    
    return {
        "score": score,
        "total": len(questions),
        "passed": passed,
        "message": "Quiz completed successfully! You are now verified for this skill." if passed else "Quiz completed. Try again to get verified."
    }

@api_router.get("/auth/profile")
async def get_user_profile(current_user: User = Depends(get_current_user)):
    if current_user.user_type == UserType.WORKER:
        worker = await db.workers.find_one({"user_id": current_user.id})
        if worker:
            return {**Worker(**worker).dict(), "user": current_user.dict()}
        else:
            return {"user": current_user.dict(), "worker_profile": None}
    else:
        customer = await db.customers.find_one({"user_id": current_user.id})
        if customer:
            return {**Customer(**customer).dict(), "user": current_user.dict()}
        else:
            return {"user": current_user.dict(), "customer_profile": None}

@api_router.get("/skills")
async def get_skills():
    return {"skills": [skill.value for skill in SkillType]}

@api_router.get("/")
async def root():
    return {"message": "WorkBridge API is running"}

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

@app.on_event("startup")
async def startup_event():
    await init_quiz_questions()
    logger.info("WorkBridge API started successfully")

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()