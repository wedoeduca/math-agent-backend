
from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel # Import BaseModel
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch # Import inch
from reportlab.pdfgen import canvas
import io
import random

app = FastAPI()

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], # Allows all origins during development. RESTRICT THIS IN PRODUCTION!
    allow_credentials=True,
    allow_methods=["*"], # Allows all methods
    allow_headers=["*"], # Allows all headers
)

# Define Pydantic model for the request body
class WorksheetRequest(BaseModel):
    grade: int
    topic: str
    count: int = 10
    difficulty: str = "medium"

# 示例：数学题目生成逻辑 (placeholder for now)
def generate_math_problems(grade: int, topic: str, count: int, difficulty: str):
    print(f"DEBUG: Generating problems for Grade: {grade}, Topic: {topic}, Count: {count}, Difficulty: {difficulty}")
    problems = []
    answers = []
    
    if topic.lower() == "multiplication":
        for _ in range(count):
            # For 3-digit by 3-digit multiplication for grade 4+
            num1 = random.randint(100, 999)
            num2 = random.randint(100, 999)
            product = num1 * num2
            problem_str = f"{num1} x {num2} ="
            answer = str(product)
            problems.append(problem_str)
            answers.append(answer)
    elif topic.lower() == "addition":
        for _ in range(count):
            # Basic addition for demonstration
            num1 = random.randint(10 * grade, 100 * grade)
            num2 = random.randint(1, 10 * grade)
            problem_str = f"{num1} + {num2} ="
            answer = str(num1 + num2)
            problems.append(problem_str)
            answers.append(answer)
    else:
        # Default to simple addition if topic is not recognized
        for _ in range(count):
            num1 = random.randint(10 * grade, 100 * grade)
            num2 = random.randint(1, 10 * grade)
            problem_str = f"{num1} + {num2} ="
            answer = str(num1 + num2)
            problems.append(problem_str)
            answers.append(answer)
        print(f"DEBUG: Topic '{topic}' not specifically handled. Defaulting to addition.")
        
    print(f"DEBUG: Generated {len(problems)} problems.")
    return problems, answers

def create_pdf(problems, answers, grade, topic, filename_suffix="Questions"):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=letter)
    width, height = letter
    
    # Simplified Title for debugging
    c.setFont("Helvetica-Bold", 24)
    c.drawString(1*inch, height - 0.8*inch, f"Math Worksheet ({filename_suffix})")
    c.setFont("Helvetica", 12)
    c.drawString(1*inch, height - 1.1*inch, "Name: _________________________ Date: _________________________")
    
    y = height - 1.8*inch
    x_start = 0.5*inch
    col_width = 3.5*inch
    row_height = 0.7*inch
    
    c.setFont("Helvetica", 14)
    for i, problem_str in enumerate(problems):
        col = i % 2
        row = i // 2
        
        current_x = x_start + col * col_width
        current_y = y - row * row_height

        c.drawString(current_x, current_y, f"{i+1}. {problem_str} ")
        if filename_suffix == "Questions":
            c.line(current_x + 1.2*inch, current_y - 0.05*inch, current_x + 2.5*inch, current_y - 0.05*inch)
        elif filename_suffix == "Answers":
            c.drawString(current_x + 1.8*inch, current_y, answers[i])

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer

@app.get("/")
async def read_root():
    return {"message": "Welcome to Math Agent App Backend!"}

@app.post("/generate-worksheet/")
async def generate_worksheet(
    request: WorksheetRequest # Accept Pydantic model as request body
):
    problems, answers = generate_math_problems(request.grade, request.topic, request.count, request.difficulty)
    
    # Generate Questions PDF
    questions_pdf_buffer = create_pdf(problems, answers, request.grade, request.topic, "Questions")
    
    # Generate Answers PDF
    answers_pdf_buffer = create_pdf(problems, answers, request.grade, request.topic, "Answers")
    
    # For now, we'll return the questions PDF directly.
    # In a real app, you might serve both, or combine them into a zip, or provide download links.
    return Response(content=questions_pdf_buffer.getvalue(), media_type="application/pdf", 
                    headers={"Content-Disposition": f"attachment; filename='Grade_{request.grade}_{request.topic}_Questions.pdf'"})

