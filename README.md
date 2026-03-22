# TutorFlow – Remote Learning Assistant (Intel Unnati Project)

## 📌 Overview

**TutorFlow** is an AI-powered remote learning assistant developed as part of the **Intel Unnati Industrial Training Program**.

The system allows users to upload textbook content and ask questions. It uses a **context pruning pipeline** to efficiently retrieve only relevant sections, reducing unnecessary processing and improving response accuracy.

---

## 🚀 Key Features

* 📚 Upload and process textbook PDFs
* 🤖 AI-based question answering system
* ⚡ Context Pruning for efficient data retrieval
* 📊 Displays chunks searched & API cost saved
* 🧠 Subject-based learning (Physics, Math, Biology)
* 💻 Clean and responsive UI

---

## 🧠 How It Works

1. User uploads a textbook (PDF)
2. Text is divided into chunks
3. Relevant chunks are retrieved using context pruning
4. AI model processes only filtered data
5. Response is generated based on selected context

---

## 🛠️ Tech Stack

### Frontend

* HTML
* CSS
* JavaScript

### Backend

* Python
* Flask (or FastAPI – update if needed)

### AI / Processing

* LLM Integration
* Context Pruning Algorithm
* Text Chunking & Retrieval

### Tools

* VS Code
* Git & GitHub

---

## 📂 Project Structure

```id="a91k2m"
REMOTE_TUTOR/
│
├── frontend/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── app.py
├── server.py
├── ingestion.py
├── retrieval.py
├── llm.py
├── textbook.txt
├── requirements.txt
└── README.md
```

---

## ⚙️ Setup Instructions

1. Clone the repository:

```id="kl91sd"
git clone https://github.com/your-username/tutorflow.git
```

2. Navigate to project:

```id="ps82ks"
cd tutorflow
```

3. Install dependencies:

```id="zx91ka"
pip install -r requirements.txt
```

4. Run the server:

```id="u72kls"
python server.py
```

5. Open in browser:

```
http://localhost:8000
```

---

## 📸 Application Preview

* Sidebar shows system architecture and uploaded file
* Chat interface for asking questions
* Displays retrieved sections and processed chunks

---

## 🎯 Objective

* Improve learning accessibility using AI
* Optimize LLM usage using context pruning
* Build a real-world educational tool

---

## 📈 Future Improvements

* Add user authentication
* Support multiple textbooks
* Improve UI/UX
* Deploy on cloud (AWS / GCP)
* Add voice-based interaction

---

## 📄 Note

This project is developed for educational purposes under the **Intel Unnati Program** and demonstrates practical implementation of AI in education.

---

## ⭐ Acknowledgment

Thanks to the **Intel Unnati Program** for providing the opportunity to work on real-world AI-based solutions.
