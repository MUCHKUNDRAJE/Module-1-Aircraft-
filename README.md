# ✈️ Aircraft Technical Manual Search & Score Inspector

An end-to-end semantic vector search and manual chunk score inspection system for aviation technical manuals. This application parses complex technical PDFs, converts text into dense vector embeddings, stores them in isolated Chroma vector databases, and provides a sleek Streamlit Dark Mode interface to search across manuals, pick specific documents, and analyze chunk distance scores and relevance percentages.

---

## 📌 Table of Contents

- [Overview](#overview)
- [How It Works (Pipeline Flow)](#how-it-works-pipeline-flow)
- [Algorithms & Mathematics Applied](#algorithms--mathematics-applied)
- [File Structure & Component Roles](#file-structure--component-roles)
- [How to Run (Windows, Linux, macOS)](#how-to-run-windows-linux-macos)
  - [Instant 1-Command Launcher (Recommended)](#1-instant-1-command-launcher-recommended)
  - [Manual Execution](#2-manual-execution)
- [Technical Manuals Included](#technical-manuals-included)

---

## 📖 Overview

Maintenance technicians and aerospace engineers frequently need to search through thousands of pages of dense aircraft maintenance handbooks (CFM56 engines, FAA Airframe & Powerplant handbooks). Traditional keyword search fails when maintenance terms differ or when technical contexts are spread across complex two-column layouts.

This project solves that by:
1. Extracting text and diagrams using column-aware PDF parsing.
2. Chunking text semantically while maintaining context.
3. Transforming text into 768-dimensional dense vector space using **BAAI/bge-base-en-v1.5**.
4. Performing nearest-neighbor vector similarity searches in **ChromaDB**.
5. Displaying raw distance scores, calculated relevance percentages, text snippets, and extracted page diagrams in a Streamlit Dark Mode web application and terminal console.

---

## 🔄 How It Works (Pipeline Flow)

```text
 ┌───────────────────────────┐
 │ 1. Technical PDF Manuals  │ (manual/ directory)
 └─────────────┬─────────────┘
               │
               ▼
 ┌───────────────────────────┐
 │ 2. Column-Aware PDF Parse │ (pdfplumber & pypdf)
 └─────────────┬─────────────┘
               │
               ▼
 ┌───────────────────────────┐
 │ 3. Recursive Text Split   │ (chunk_size=1000, overlap=200)
 └─────────────┬─────────────┘
               │
               ▼
 ┌───────────────────────────┐
 │ 4. Dense Vector Embeddings│ (BAAI/bge-base-en-v1.5 -> 768-dim)
 └─────────────┬─────────────┘
               │
               ▼
 ┌───────────────────────────┐
 │ 5. Isolated Chroma Vector │ (vector-db/ directory per manual)
 └─────────────┬─────────────┘
               │
               ▼
 ┌───────────────────────────┐
 │ 6. Similarity Search      │ (Cosine Distance Metric)
 └─────────────┬─────────────┘
               │
      ┌────────┴────────┐
      ▼                 ▼
┌──────────────┐  ┌──────────────┐
│ Streamlit UI │  │ Terminal Log │
└──────────────┘  └──────────────┘
```

---

## 🧬 Algorithms & Mathematics Applied

### 1. Layout-Aware Two-Column Bounding Box Cropping
Many FAA handbooks use two-column page layouts. Standard text extractors read horizontally across columns, scrambling sentences.
- **Algorithm**: The page width $W$ and height $H$ are divided into left bounding box $(0, 0, W/2, H)$ and right bounding box $(W/2, 0, W, H)$.
- Left and right columns are extracted independently using `pdfplumber` and concatenated sequentially (Left Column $\rightarrow$ Right Column) to match human reading flow.

### 2. Context-Preserving Recursive Character Text Chunking
- **Algorithm**: `RecursiveCharacterTextSplitter` splits documents iteratively using a priority list of separators (`["\n\n", "\n", " ", ""]`).
- **Configuration**: `chunk_size = 1000` characters, `chunk_overlap = 200` characters.
- Overlapping ensures critical technical terms spanning chunk boundaries are not lost during vector search.

### 3. Dense Vector Embedding Transformation (BGE Model)
- **Model**: `BAAI/bge-base-en-v1.5` (Beijing Academy of Artificial Intelligence).
- **Dimension**: Transforms text into 768-dimensional normalized embedding vectors.
- **Embedding Normalization**:
  $$\hat{v} = \frac{v}{\|v\|_2}$$
  Normalizing vectors simplifies cosine similarity computation to dot products.

### 4. Vector Distance & Relevance Score Calculation
Chroma DB performs similarity search and returns the **Cosine Distance** $d(u, v)$ between query vector $u$ and document chunk vector $v$:
$$d(u, v) = 1 - \frac{u \cdot v}{\|u\|_2 \|v\|_2}$$

- **Raw Chroma Distance Score**: $d \in [0.0, 2.0]$. A distance of `0.0` represents identical semantic meaning; lower values indicate higher similarity.
- **Calculated Relevance Percentage ($R$)**:
  $$R = \max\left(0.0, \left(1 - \frac{d}{2}\right) \times 100\%\right)$$
- **Score Classification Badges**:
  - 🟢 **High Match**: Relevance $\ge 75\%$ or Distance $\le 0.40$
  - 🟡 **Medium Match**: Relevance $55\% \le R < 75\%$ or Distance $\le 0.70$
  - 🔴 **Low Match**: Relevance $< 55\%$ or Distance $> 0.70$

---

## 📁 File Structure & Component Roles

Here is the exact breakdown of every file in the repository and its role:

```text
module-1 Aircraft/
├── streamlit_app.py   # Main Streamlit Dark Mode web application
├── pdf_tools.py       # Core NLP engine: PDF parsing, embeddings & Chroma search
├── run.py             # Cross-platform 1-command Python launcher script
├── run.bat            # One-click Windows batch launcher
├── run.sh             # One-click Linux/macOS bash launcher
├── requirements.txt   # Essential project dependencies
├── README.md          # Project documentation (this file)
├── manual/            # Raw technical PDF manuals directory
├── vector-db/         # Persistent Chroma vector databases (one folder per manual)
└── image_holder/      # Extracted images and figures from PDF manuals
```

### File Responsibilities:

| File Name | Description & Role in Project |
| :--- | :--- |
| **`streamlit_app.py`** | **Web Application Interface**: Built with Streamlit in a Dark Theme design. Provides the user query input bar, top-$k$ slider, search trigger, manual pick tabs, metrics summary cards, relevance progress bars, chunk expanders, and page diagram rendering. |
| **`pdf_tools.py`** | **Backend Vector & PDF Engine**: Handles two-column PDF text extraction, image saving, `RecursiveCharacterTextSplitter` chunking, `HuggingFaceEmbeddings` initialization, Chroma DB creation/querying, and formatted terminal logging. |
| **`run.py`** | **Automatic Setup & Launcher**: Checks if `.venv` exists (creates it if missing), installs missing packages from `requirements.txt`, and launches `streamlit_app.py` automatically. |
| **`run.bat`** | **Windows Shortcut**: Batch script wrapper allowing Windows users to double-click or type `run.bat` to start the app instantly. |
| **`run.sh`** | **Linux/macOS Shortcut**: Bash script wrapper for Unix-like operating systems (`bash run.sh`). |
| **`requirements.txt`** | **Package List**: Lists minimal dependencies required to run the application (`streamlit`, `chromadb`, `sentence-transformers`, `langchain-huggingface`, `pypdf`, `pdfplumber`, `pandas`). |
| **`manual/`** | **PDF Directory**: Contains the raw PDF technical manuals to be ingested. |
| **`vector-db/`** | **Vector Store**: Contains persistent Chroma DB files organized by manual collection keys. |
| **`image_holder/`** | **Extracted Assets**: Stores page figures and diagrams extracted during PDF ingestion. |

---

## 🚀 How to Run (Windows, Linux, macOS)

### 1. Instant 1-Command Launcher (Recommended)

No need to manually create virtual environments or install packages. The launcher does everything automatically.

#### 🪟 On Windows:
Open PowerShell or Command Prompt in the repository folder and run:
```powershell
python run.py
```
*(or simply double-click **`run.bat`**)*

#### 🐧 / 🍎 On Linux or macOS:
Open a terminal in the repository folder and run:
```bash
python3 run.py
```
*(or run **`bash run.sh`**)*

---

### 2. Manual Execution

If you prefer to set up and run the application manually:

1. **Create and activate a virtual environment**:
   - **Windows (PowerShell)**:
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **Linux/macOS**:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

2. **Install requirements**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch Streamlit**:
   ```bash
   streamlit run streamlit_app.py
   ```

4. **Access Web App**: Open your browser at `http://localhost:8501`.

---

## 📚 Technical Manuals Included

The system includes pre-ingested vector stores for the following manuals:

1. **`MANUAL-MOTOR-CFM56`**: CFM56 Turbofan Engine Maintenance Manual — Engine internals, oil system, fuel system, engine removal/installation, and repairs.
2. **`FAA-H-8083-31B`**: FAA Aviation Maintenance Technician Handbook (Airframe) — Structures, hydraulic systems, landing gear, and airframe inspection.
3. **`amtg_handbook`**: Aviation Maintenance Technician General Handbook — General aircraft science, tools, materials, regulations, and basic practices.
4. **`amt_powerplant_handbook`**: Aviation Maintenance Technician Powerplant Handbook — Reciprocating & turbine engines, propellers, lubrication, ignition, and exhaust.
