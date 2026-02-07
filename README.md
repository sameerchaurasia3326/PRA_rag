# PRA COREP Reporting Assistant

A RAG-based tool designed to assist with COREP (Common Reporting) classifications by retrieving relevant PRA (Prudential Regulation Authority) rules and applying deterministic logic and LLM reasoning.

## Features

-   **Retrieval Augmented Generation (RAG)**: Retrieves relevant PRA rules from a vector database (FAISS) based on user scenarios.
-   **Deterministic Rule Engine**: Applies heuristic rules to filter scenarios before LLM analysis.
-   **LLM Reasoning**: Uses a Large Language Model (via OpenRouter) to analyze scenarios against retrieved rules and determine capital eligibility (e.g., CET1, AT1, Tier 2).
-   **COREP Mapping**: Maps identified concepts to specific COREP C 01.00 template rows and columns.
-   **Audit Trail**: Provides a detailed audit trail of the decision-making process.

## file Structure

-   `main.py`: The entry point for the application. Handles user input (CLI or interactive), orchestrates the workflow, and displays the final report.
-   `rag_engine.py`: Handles checking and retrieving relevant rules from the FAISS index using `langchain`.
-   `rule_engine.py`: Contains deterministic logic and heuristics for validating features and checking eligibility.
-   `llm_logic.py`: Interfaces with the LLM (OpenAI compatible API) to generate reasoning and JSON outputs.
-   `corep_mapper.py`: Maps the LLM's conceptual output to specific COREP template cells using a hardcoded dictionary (`corep_c_01_00_mapping.csv` is also used/loaded if available).
-   `ingest_rulebook.py`: (Presumed) Script to ingest rulebooks and create the `pra_rulebook_index`.

## Setup

1.  **Clone the repository**:
    ```bash
    git clone <repository-url>
    cd <repository-directory>
    ```

2.  **Create and activate a virtual environment**:
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Environment Variables**:
    Create a `.env` file in the root directory and add your OpenRouter API key:
    ```env
    OPENROUTER_API_KEY=your_api_key_here
    ```

## Usage

**Interactive Mode**:
Run the main script without arguments:
```bash
python main.py
```
Enter your scenario when prompted.

**CLI Mode**:
Run the main script with the scenario as an argument:
```bash
python main.py "Perpetual bond with no call option issued by a bank..."
```
