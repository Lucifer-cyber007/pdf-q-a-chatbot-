# PDF Question-Answering System (RAG Chatbot)

A production-ready PDF question-answering system built with FastAPI, ChromaDB, and Groq's LLM API. Upload PDFs and ask questions about their content using Retrieval-Augmented Generation (RAG).

## 🚀 Features

- **Multi-PDF Support**: Upload and query multiple PDF documents
- **Smart Chunking**: Intelligent text splitting with overlap for better context
- **Fast Embeddings**: CPU-friendly Sentence Transformers for vector generation
- **Vector Search**: ChromaDB for efficient similarity search
- **LLM-Powered Answers**: Groq's ultra-fast Llama 3.1 for response generation
- **Source Citations**: Automatic page number references
- **Conversation Memory**: Context-aware follow-up questions
- **RESTful API**: Clean FastAPI endpoints

## 📋 Prerequisites

- Python 3.9+
- Groq API Key ([Get one free](https://console.groq.com/keys))

## 🛠️ Installation

### 1. Clone and Setup

```bash
cd pdf-qa-chatbot/backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the `backend` directory:

```bash
GROQ_API_KEY=your_groq_api_key_here
```

Get your Groq API key from: https://console.groq.com/keys

## 🏃 Running the Application

### Start the server:

```bash
cd backend
uvicorn app.main:app --reload
```

The API will be available at: `http://localhost:8000`

Interactive docs: `http://localhost:8000/docs`

## 📚 API Endpoints

### 1. Upload PDF

```bash
POST /api/upload
```

**Example using curl:**
```bash
curl -X POST "http://localhost:8000/api/upload" \
  -F "file=@your_document.pdf"
```

**Response:**
```json
{
  "message": "PDF uploaded and processed successfully",
  "collection_name": "your_document",
  "chunks_created": 42,
  "filename": "your_document.pdf"
}
```

### 2. Ask Question

```bash
POST /api/ask
```

**Example:**
```bash
curl -X POST "http://localhost:8000/api/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "collection_name": "your_document",
    "question": "What is the main topic of this document?"
  }'
```

**Response:**
```json
{
  "answer": "The main topic of this document is...",
  "citations": ["Page 1", "Page 3"],
  "source_chunks": ["Chunk 1 text...", "Chunk 2 text..."],
  "collection_name": "your_document"
}
```

### 3. List Collections

```bash
GET /api/collections
```

### 4. Delete Collection

```bash
DELETE /api/collections/{collection_name}
```

## 🧪 Testing

### Test with Python:

```python
import requests

# Upload PDF
with open('sample.pdf', 'rb') as f:
    response = requests.post(
        'http://localhost:8000/api/upload',
        files={'file': f}
    )
    print(response.json())

# Ask question
response = requests.post(
    'http://localhost:8000/api/ask',
    json={
        'collection_name': 'sample',
        'question': 'What is this document about?'
    }
)
print(response.json())
```

## 🏗️ Project Structure

```
pdf-qa-chatbot/
├── backend/
│   ├── app/
│   │   ├── main.py              # FastAPI application
│   │   ├── config.py            # Configuration settings
│   │   ├── models.py            # Pydantic models
│   │   ├── routes/
│   │   │   ├── upload.py        # PDF upload endpoints
│   │   │   └── chat.py          # Q&A endpoints
│   │   └── services/
│   │       ├── pdf_processor.py # PDF text extraction
│   │       ├── embeddings.py    # Vector embeddings
│   │       └── retriever.py     # RAG logic
│   ├── data/
│   │   ├── uploads/             # Uploaded PDFs
│   │   └── chroma_db/           # Vector database
│   ├── requirements.txt
│   └── .env
└── README.md
```

## ⚙️ Configuration

Edit `backend/app/config.py` to customize:

- **Embedding Model**: Change `EMBEDDING_MODEL` for different embeddings
- **LLM Model**: Switch `LLM_MODEL` to use different Groq models
- **Chunk Size**: Adjust `CHUNK_SIZE` for longer/shorter chunks
- **Temperature**: Modify `TEMPERATURE` for more creative/focused responses

## 🎯 Use Cases

- Research paper analysis
- Legal document Q&A
- Technical documentation assistant
- Meeting notes summarization
- Knowledge base queries

## 🐛 Troubleshooting

### Error: "GROQ_API_KEY not found"
- Make sure `.env` file exists in `backend/` directory
- Verify the API key is correct

### Error: "Could not extract text from PDF"
- Check if PDF is not password-protected
- Ensure PDF contains selectable text (not scanned images)

### Slow responses
- First query loads models (takes 5-10 seconds)
- Subsequent queries are much faster
- Consider using smaller PDFs (<100 pages) for testing

## 📈 Future Enhancements

- [ ] Multi-PDF querying (query across multiple documents)
- [ ] Image/table extraction from PDFs
- [ ] Frontend web interface
- [ ] User authentication
- [ ] Conversation history storage
- [ ] Export Q&A sessions

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

MIT License - feel free to use this project for learning and development.

## 🙏 Acknowledgments

- **FastAPI** for the web framework
- **ChromaDB** for vector storage
- **Sentence Transformers** for embeddings
- **Groq** for blazing-fast LLM inference
- **PyPDF2** for PDF processing

---

Made with ❤️ for AI/ML interviews and learning