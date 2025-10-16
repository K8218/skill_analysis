import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
from s3_utils import list_pdfs, get_pdf_bytes
from pdf_parser import extract_text_from_pdf_bytes, parse_resume
from qdrant_utils import insert_resume, qdrant, COLLECTION
from embeddings import get_embeddings

load_dotenv()
app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {"message": "SkillAnalytics API is running"}


@app.get("/stats/overview")
async def stats_overview():
    """Aggregate CPD levels, skills, and experience bands for dashboard."""
    all_payloads = []
    next_page = None
    
    while True:
        try:
            result = qdrant.scroll(
                collection_name=COLLECTION,
                limit=100,
                with_vectors=False,
                with_payload=True,
                offset=next_page
            )
            points, next_page = result
            all_payloads.extend([p.payload for p in points])
            
            if next_page is None:
                break
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error scrolling Qdrant: {e}")

    cpd_levels = {}
    skills_count = {}
    experience_bands = {}

    for payload in all_payloads:
        cpd = payload.get("cpd_level", "Unknown")
        cpd_levels[cpd] = cpd_levels.get(cpd, 0) + 1

        for skill in payload.get("skills", []):
            skills_count[skill] = skills_count.get(skill, 0) + 1

        exp_band = payload.get("experience_band", "Unknown")
        experience_bands[exp_band] = experience_bands.get(exp_band, 0) + 1

    return {
        "cpd_levels": cpd_levels,
        "skills": skills_count,
        "experience_bands": experience_bands
    }


@app.post("/upload_all_resumes/")
async def upload_all_resumes():
    """Ingest all PDFs from S3, parse, embed, and store in Qdrant."""
    try:
        pdf_keys = list_pdfs()
        if not pdf_keys:
            return {"message": "No PDF files found in S3.", "data": []}
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error accessing S3: {e}")

    processed_resumes = []
    for pdf_key in pdf_keys:
        try:
            pdf_bytes = get_pdf_bytes(pdf_key)
            text = extract_text_from_pdf_bytes(pdf_bytes)
            resume_data = parse_resume(text)
            
            if not resume_data.get("name"):
                resume_data["name"] = pdf_key.replace(".pdf", "").replace("_", " ").title()
            
            skills_list = resume_data.get("skills", [])
            embedding = get_embeddings(skills_list) if skills_list else [0.0] * 384
            
            insert_resume(resume_data, vector=embedding)

            resume_data_with_path = {
                "s3_path": f"s3://{os.getenv('S3_BUCKET')}/{pdf_key}",
                **resume_data
            }
            processed_resumes.append(resume_data_with_path)

        except Exception as e:
            print(f"⚠️ Skipping {pdf_key} due to error: {e}")

    return {
        "message": f"Processed {len(processed_resumes)} resumes successfully.",
        "data": processed_resumes
    }
