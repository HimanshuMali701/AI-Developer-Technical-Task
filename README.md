# Streaming Document Summarizer API

A document summarization REST API built using **FastAPI, Hugging Face Transformers, and MongoDB**. The application generates summaries of long documents and streams the generated text progressively to clients instead of waiting for the complete summary.

The API supports direct text input as well as uploaded TXT and PDF documents.

---

## 1. Project Overview

The Streaming Document Summarizer API solves the problem of waiting for long document summarization tasks to finish before receiving a response.

It uses a pretrained Hugging Face summarization model to generate summaries and FastAPI's `StreamingResponse` to deliver generated text progressively.

The application also stores completed summarization requests in MongoDB for logging and future reference.

### Key Objectives

- Generate summaries from long text documents.
- Stream generated summary chunks in real time.
- Support TXT and PDF file uploads.
- Validate incoming text and uploaded documents.
- Store completed request logs in MongoDB.
- Provide a clean and modular FastAPI architecture.

---

## 2. Features

- Real-time streaming summarization.
- Hugging Face pretrained model integration.
- Text-based summarization through JSON requests.
- TXT and PDF document upload support.
- Automatic text extraction from uploaded files.
- Input validation (minimum 100 characters).
- Configurable maximum and minimum summary lengths.
- MongoDB logging for completed requests.
- Processing time tracking.
- Error handling for invalid inputs and unsupported files.

---

## 3. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| FastAPI | REST API framework |
| Hugging Face Transformers | Pretrained summarization model |
| PyTorch | Model inference |
| TextIteratorStreamer | Progressive text generation |
| MongoDB | Request and summary logging |
| PyMongo | MongoDB connectivity |
| Uvicorn | ASGI server |
| PyPDF2 / pypdf | PDF text extraction |
| Postman | API testing |

---

## 4. Project Structure

```text
streaming-document-summarizer/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   │
│   ├── config/
│   │   ├── __init__.py
│   │   └── database.py
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   └── summarize.py
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── summarizer.py
│   │   └── file_parser.py
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   └── schemas.py
│   │
│   └── utils/
│       └── __init__.py
│
├── screenshots/
│   ├── text_streaming.png
│   ├── txt_streaming.png
│   ├── pdf_streaming.png
│   └── mongodb_logs.png
│
├── postman_collection.json
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## 5. Installation and Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/hari-logicgo/AI-Developer-Technical-Task.git
```

### Step 2: Navigate to the Project Directory

```bash
cd AI-Developer-Technical-Task
```

### Step 3: Switch to Your Submission Branch

```bash
git checkout Rishika-Modi
```

### Step 4: Create a Virtual Environment

```bash
python -m venv venv
```

Activate the environment.

**Windows:**

```bash
venv\Scripts\activate
```

**Linux / macOS:**

```bash
source venv/bin/activate
```

### Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 6. Python Dependencies

The project uses the following major dependencies:

```text
fastapi
uvicorn
transformers
torch
pymongo
python-dotenv
pydantic
python-multipart
pypdf
```

Install all dependencies using:

```bash
pip install -r requirements.txt
```

---

## 7. Hugging Face Model Download

The application uses the pretrained summarization model:

**Model:** `sshleifer/distilbart-cnn-12-6`

Hugging Face model link:

https://huggingface.co/sshleifer/distilbart-cnn-12-6

The model and tokenizer are loaded using the Transformers library.

```python
from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM
)

MODEL_NAME = "sshleifer/distilbart-cnn-12-6"

tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_NAME)
```

The model is initialized once during application startup to avoid repeatedly loading model weights for every API request.

The model is downloaded and cached locally by Hugging Face when it is first loaded.

---

## 8. MongoDB Configuration

MongoDB is used to store completed summarization request logs.

### Database Details

| Property | Value |
|---|---|
| Database | document_summarizer |
| Collection | api_logs |
| Database Driver | PyMongo |

### Environment Variables

Create a `.env` file in the project root:

```env
MONGO_URI=mongodb://localhost:27017/
DATABASE_NAME=document_summarizer
COLLECTION_NAME=api_logs
MODEL_NAME=sshleifer/distilbart-cnn-12-6
```

For MongoDB Atlas, replace the local MongoDB URI with your Atlas connection string.

### MongoDB Logging

After successful summary generation, the application stores details such as:

- Request ID
- Original input text
- Generated summary
- Model name
- Request status
- Processing time
- Creation timestamp

Example MongoDB record:

```json
{
  "request_id": "unique-request-id",
  "input_text": "Original document content",
  "summary": "Generated document summary",
  "model_name": "sshleifer/distilbart-cnn-12-6",
  "status": "completed",
  "processing_time": 5.42,
  "created_at": "2026-12-04T12:00:00"
}
```

MongoDB logging is performed after successful completion of the summarization process.

---

## 9. API Endpoints

The application provides two main summarization endpoints.

### Route 1: Text-Based Streaming Summarization

**Endpoint:**

```http
POST /api/v1/summarize/stream
```

**Content-Type:**

```text
application/json
```

**Request Body:**

```json
{
  "text": "Your document text with at least 100 characters...",
  "max_length": 150,
  "min_length": 40
}
```

**Parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| text | string | Required | Input document |
| max_length | integer | 150 | Maximum summary length |
| min_length | integer | 40 | Minimum summary length |

**Functionality:**

1. Accepts document text through JSON.
2. Validates that the input contains at least 100 characters.
3. Tokenizes the document.
4. Generates a summary using the Hugging Face model.
5. Streams generated text progressively.
6. Stores the completed request in MongoDB.

### Route 2: File-Based Streaming Summarization

**Endpoint:**

```http
POST /api/v1/summarize/file/stream
```

**Content-Type:**

```text
multipart/form-data
```

**Request Parameters:**

| Parameter | Type | Default | Description |
|---|---|---|---|
| file | File | Required | TXT or PDF document |
| max_length | integer | 150 | Maximum summary length |
| min_length | integer | 40 | Minimum summary length |

**Supported File Formats:**

- `.txt`
- `.pdf`

**Functionality:**

1. Accepts an uploaded TXT or PDF document.
2. Extracts text from the uploaded file.
3. Validates the extracted text.
4. Generates a summary using the pretrained model.
5. Streams generated summary chunks.
6. Stores the completed request in MongoDB.

---

## 10. Streaming Implementation

The application uses Hugging Face's `TextIteratorStreamer` together with Python background threading and FastAPI's `StreamingResponse`.

### TextIteratorStreamer

`TextIteratorStreamer` allows generated text to be consumed progressively rather than waiting for the entire summary.

It retrieves generated text from the model's generation process and makes the text available as iterable chunks.

### Background Threading

Model generation is a blocking operation.

Running model generation directly inside the streaming generator would prevent it from yielding output until generation finishes.

To avoid this issue, the application runs `model.generate()` in a separate background thread.

The streaming generator consumes the output from `TextIteratorStreamer` while model generation continues in the background.

### FastAPI StreamingResponse

FastAPI's `StreamingResponse` sends generated text progressively to the client.

This improves the user experience because clients can start receiving summary output before the complete summary has been generated.

### Streaming Workflow

```text
Client Request
      |
      v
FastAPI Endpoint
      |
      v
Input Validation
      |
      v
Tokenizer
      |
      v
TextIteratorStreamer
      |
      +----------------------+
      |                      |
      v                      v
Background Thread      Stream Generator
      |                      |
      v                      v
Model Generation        Receive Chunks
      |                      |
      +----------------------+
                  |
                  v
          StreamingResponse
                  |
                  v
             Client
                  |
                  v
          Completed Summary
                  |
                  v
             MongoDB
```

The generation configuration uses `num_beams=1` because the current Transformers `TextIteratorStreamer` implementation does not support beam search.

---

## 11. MongoDB Logging

MongoDB stores completed summarization requests.

The application logs:

- Original document content.
- Generated summary.
- Model information.
- Processing time.
- Request status.
- Timestamp.

Logging takes place after successful generation so that the stored record contains the completed summary.

The MongoDB collection used by the application is:

```text
document_summarizer
    |
    └── api_logs
```

---

## 12. Postman Testing

All API endpoints are tested using Postman.

### Test 1: Text Streaming

**Method:** POST

```text
http://127.0.0.1:8000/api/v1/summarize/stream
```

Body → raw → JSON.

![Text Streaming Response](screenshots/text_streaming.png)

### Test 2: TXT File Streaming

**Method:** POST

```text
http://127.0.0.1:8000/api/v1/summarize/file/stream
```

Body → form-data.

| Key | Type |
|---|---|
| file | File |
| max_length | Text |
| min_length | Text |

![TXT Streaming Response](screenshots/txt_streaming.png)

### Test 3: PDF File Streaming

**Method:** POST

```text
http://127.0.0.1:8000/api/v1/summarize/file/stream
```

Body → form-data.

| Key | Type |
|---|---|
| file | File |
| max_length | Text |
| min_length | Text |

![PDF Streaming Response](screenshots/pdf_streaming.png)

### Test 4: Validation Error

Send an input containing fewer than 100 characters.

Expected response:

```http
400 Bad Request
```

This verifies that short or invalid document inputs are rejected.

### MongoDB Records

The following screenshot demonstrates completed summarization requests stored in MongoDB.

![MongoDB Logs](screenshots/mongodb_logs.png)

### Postman Collection

The exported Postman collection is available in:

```text
postman_collection.json
```

It contains the requests used to test the summarization endpoints and validation behavior.

---

## 13. How to Run the Project

Start MongoDB locally or configure your MongoDB Atlas connection.

Activate your virtual environment and run:

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

FastAPI Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

Use Swagger UI or Postman to test the endpoints.

---

## 14. AI Tools Used

AI tools were used for syntax lookup, debugging assistance, and understanding implementation concepts during development.

**ChatGPT Conversation Links:**

- Project architecture and MongoDB connection strategy: [ADD PUBLIC CHAT LINK]
- Hugging Face streaming error debugging: [ADD PUBLIC CHAT LINK]
- API testing and submission guidance: [ADD PUBLIC CHAT LINK]

All links should be publicly accessible.

---

## 15. Author

**Name:** Himanshu Mali

**Project:** Streaming Document Summarizer API

**GitHub Repository:**

https://github.com/HimanshuMali701/AI-Developer-Technical-Task


---

## 16. Conclusion

The Streaming Document Summarizer API demonstrates the integration of FastAPI, Hugging Face Transformers, and MongoDB to build a real-time document summarization application.

By using `TextIteratorStreamer`, background threading, and FastAPI's `StreamingResponse`, the application delivers generated summaries progressively.

The application supports both direct text input and uploaded TXT/PDF documents while maintaining completed request logs in MongoDB.