from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Import routers directly (NOT from __init__.py)
from app.routes.upload import router as upload_router
from app.routes.chat import router as chat_router

# Create FastAPI app
app = FastAPI(
    title="PDF Question-Answering System",
    description="RAG-based chatbot for querying PDF documents",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify exact origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (frontend) - must be before API routers to avoid conflicts
import os
frontend_path = os.path.join(os.path.dirname(__file__), "..", "..", "frontend")
app.mount("/static", StaticFiles(directory=frontend_path), name="static")

# Include routers
app.include_router(upload_router, prefix="/api", tags=["Upload"])
app.include_router(chat_router, prefix="/api", tags=["Chat"])

# Serve index.html for root path
@app.get("/")
def read_root():
    """Serve the main frontend interface"""
    index_path = os.path.join(frontend_path, "index.html")
    with open(index_path, "r", encoding="utf-8") as f:
        return HTMLResponse(content=f.read())

@app.get("/api-info")
def api_info():
    """API information endpoint"""
    return {
        "message": "PDF Q&A API is running",
        "version": "1.0.0",
        "docs": "/docs",
        "test_interface": "/test"
    }

@app.get("/health")
def health_check():
    """Health check endpoint"""
    groq_configured = bool(os.getenv("GROQ_API_KEY")) and os.getenv("GROQ_API_KEY") != "your_groq_api_key_here"
    return {
        "status": "healthy",
        "groq_api_configured": groq_configured
    }

@app.get("/test.html")
async def redirect_test():
    """Redirect /test.html to /static/test.html for better UX"""
    return RedirectResponse(url="/static/test.html")

@app.get("/test", response_class=HTMLResponse)
def test_interface():
    """Simple HTML test interface"""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>PDF Q&A Test Interface</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            body {
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }
            .container {
                max-width: 900px;
                margin: 0 auto;
                background: white;
                border-radius: 15px;
                box-shadow: 0 10px 40px rgba(0,0,0,0.2);
                overflow: hidden;
            }
            .header {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 40px;
                text-align: center;
            }
            .header h1 {
                font-size: 2.5em;
                margin-bottom: 10px;
            }
            .status-badge {
                display: inline-block;
                padding: 8px 20px;
                background: rgba(255,255,255,0.2);
                border-radius: 20px;
                font-size: 0.9em;
                margin-top: 10px;
            }
            .content {
                padding: 40px;
            }
            .status-box {
                padding: 20px;
                background: #d4edda;
                border: 2px solid #c3e6cb;
                border-radius: 10px;
                color: #155724;
                margin-bottom: 30px;
                font-weight: bold;
                font-size: 1.1em;
            }
            .section {
                margin-bottom: 30px;
            }
            .section h2 {
                color: #333;
                margin-bottom: 15px;
                font-size: 1.5em;
            }
            .links {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 15px;
                margin-bottom: 30px;
            }
            .link-card {
                display: block;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                text-decoration: none;
                border-radius: 10px;
                text-align: center;
                transition: transform 0.3s, box-shadow 0.3s;
                font-weight: bold;
            }
            .link-card:hover {
                transform: translateY(-5px);
                box-shadow: 0 10px 20px rgba(102, 126, 234, 0.3);
            }
            .steps {
                background: #f8f9fa;
                padding: 20px;
                border-radius: 10px;
                border-left: 4px solid #667eea;
            }
            .steps ol {
                margin-left: 20px;
            }
            .steps li {
                margin-bottom: 10px;
                line-height: 1.6;
                color: #333;
            }
            .steps code {
                background: #e9ecef;
                padding: 2px 8px;
                border-radius: 4px;
                font-family: 'Courier New', monospace;
                color: #d63384;
            }
            .footer {
                text-align: center;
                padding: 20px;
                background: #f8f9fa;
                color: #666;
                font-size: 0.9em;
            }
            .emoji {
                font-size: 1.5em;
                margin-right: 10px;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>📄 PDF Q&A System</h1>
                <p>RAG-Powered Document Question Answering</p>
                <div class="status-badge">✅ API Running</div>
            </div>
            
            <div class="content">
                <div class="status-box">
                    <span class="emoji">🎉</span>Your API is running successfully!
                </div>
                
                <div class="section">
                    <h2>📚 API Documentation</h2>
                    <div class="links">
                        <a href="/docs" class="link-card">
                            <div>📖 Swagger UI</div>
                            <small>Interactive API Docs</small>
                        </a>
                        <a href="/redoc" class="link-card">
                            <div>📘 ReDoc</div>
                            <small>Alternative Docs</small>
                        </a>
                        <a href="/health" class="link-card">
                            <div>🏥 Health Check</div>
                            <small>API Status</small>
                        </a>
                    </div>
                </div>
                
                <div class="section">
                    <h2>🚀 Quick Start Guide</h2>
                    <div class="steps">
                        <ol>
                            <li>Go to <a href="/docs"><code>/docs</code></a> to access the interactive API documentation</li>
                            <li>Try the <code>POST /api/upload</code> endpoint:
                                <ul>
                                    <li>Click "Try it out"</li>
                                    <li>Upload a PDF file</li>
                                    <li>Note the <code>collection_name</code> in the response</li>
                                </ul>
                            </li>
                            <li>Ask questions using <code>POST /api/ask</code>:
                                <ul>
                                    <li>Provide the <code>collection_name</code> from step 2</li>
                                    <li>Enter your question</li>
                                    <li>Get AI-powered answers with citations!</li>
                                </ul>
                            </li>
                        </ol>
                    </div>
                </div>
                
                <div class="section">
                    <h2>🔌 API Endpoints</h2>
                    <div class="steps">
                        <ul>
                            <li><strong>POST /api/upload</strong> - Upload PDF documents</li>
                            <li><strong>POST /api/ask</strong> - Ask questions about uploaded PDFs</li>
                            <li><strong>GET /api/collections</strong> - List all uploaded documents</li>
                            <li><strong>GET /health</strong> - Check API health status</li>
                        </ul>
                    </div>
                </div>
                
                <div class="section">
                    <h2>💡 Example Usage</h2>
                    <div class="steps">
                        <p><strong>Upload a PDF:</strong></p>
                        <pre style="background: #2d2d2d; color: #f8f8f2; padding: 15px; border-radius: 5px; overflow-x: auto;"><code>curl -X POST "http://localhost:8000/api/upload" \\
  -F "file=@document.pdf"</code></pre>
                        
                        <p style="margin-top: 20px;"><strong>Ask a Question:</strong></p>
                        <pre style="background: #2d2d2d; color: #f8f8f2; padding: 15px; border-radius: 5px; overflow-x: auto;"><code>curl -X POST "http://localhost:8000/api/ask" \\
  -H "Content-Type: application/json" \\
  -d '{
    "collection_name": "document",
    "question": "What is the main topic?"
  }'</code></pre>
                    </div>
                </div>
            </div>
            
            <div class="footer">
                Built with FastAPI, ChromaDB, and Groq LLM | Powered by RAG Technology
            </div>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.on_event("startup")
async def startup_event():
    """Run on application startup"""
    print("\n" + "=" * 60)
    print("🚀 PDF Q&A API Started Successfully!")
    print("=" * 60)
    print(f"📍 Frontend Interface: http://127.0.0.1:8000/")
    print(f"📍 API Documentation: http://127.0.0.1:8000/docs")
    print(f"📍 Alternative Docs:  http://127.0.0.1:8000/redoc")
    print(f"📍 Legacy Interface:  http://127.0.0.1:8000/static/test.html")
    print(f"📍 Health Check:      http://127.0.0.1:8000/health")
    print("=" * 60 + "\n")

@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown"""
    print("\n👋 Shutting down PDF Q&A API...\n")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)