from fastapi import FastAPI, HTTPException
from s3_utils import list_pdfs, get_pdf_bytes
from pdf_parser import extract_text_from_pdf_bytes, parse_resume
from qdrant_utils import insert_resume
from embeddings import get_embeddings

app = FastAPI()

@app.post("/upload_all_resumes/")
async def upload_all_resumes():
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
            embedding = get_embeddings(resume_data['skills'])
            insert_resume(resume_data, vector=embedding)

            # Add S3 path to JSON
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
