# Smart AI File Organizer

<p align="center">
  <img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <img alt="License MIT" src="https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge">
  <img alt="Status Beta" src="https://img.shields.io/badge/Status-Beta-f59e0b?style=for-the-badge">
  <img alt="CI" src="https://img.shields.io/github/actions/workflow/status/sarawagh27/smart-ai-file-organizer/ci.yml?branch=main&style=for-the-badge&label=CI">
  <a href="https://pypi.org/project/smart-ai-file-organizer/">
    <img alt="PyPI version" src="https://img.shields.io/pypi/v/smart-ai-file-organizer?style=for-the-badge&logo=pypi&logoColor=white&color=blue">
  </a>
  <a href="https://smart-ai-file-organizer.streamlit.app">
    <img alt="Live Demo" src="https://img.shields.io/badge/Live%20Demo-Streamlit-ff4b4b?style=for-the-badge&logo=streamlit&logoColor=white">
  </a>
</p>

<p align="center">
  <strong>Sorts messy folders by what's inside each document, not what the file is called.</strong><br>
  Preview every run, undo any of them. Command line, desktop and web.
</p>

<p align="center">
  <a href="#quick-start">Quick start</a> &middot;
  <a href="#features">Features</a> &middot;
  <a href="#how-it-works">How it works</a> &middot;
  <a href="#accuracy">Accuracy</a> &middot;
  <a href="#configuration">Configuration</a> &middot;
  <a href="#development">Development</a>
</p>

[![Web demo: four sample files are sorted into Finance, Resume, Medical and Legal](https://raw.githubusercontent.com/sarawagh27/smart-ai-file-organizer/main/docs/media/web-demo.gif)](https://smart-ai-file-organizer.streamlit.app)

**[Try it in your browser](https://smart-ai-file-organizer.streamlit.app)**: one click sorts four sample files, no upload needed.

## Quick start

```bash
pip install smart-ai-file-organizer

smart-organizer ~/Downloads --dry-run   # preview, moves nothing
smart-organizer ~/Downloads             # sort, after asking you to confirm
smart-organizer ~/Downloads --undo      # put everything back
```

```text
Before: Downloads/                 After: Downloads/
|-- scan_001.pdf                   |-- Finance/
|-- final_final.docx               |   `-- budget_march.xlsx
|-- notes.txt                      |-- Resume/
|-- report-copy.pdf                |   `-- final_final.docx
|-- IMG_2044.jpg                   |-- Research/
`-- budget_march.xlsx              |   `-- report-copy.pdf
                                   |-- Personal/
                                   |   `-- IMG_2044.jpg
                                   |-- Other/
                                   |   `-- notes.txt
                                   `-- _Duplicates/
```

## Features

- **Reads the content.** PDF, DOCX, XLSX, PPTX, TXT, CSV, EML, MSG, ZIP, PNG and JPG, with OCR for scans.
- **Safe by default.** Live runs ask first, nothing is overwritten, and every move is logged.
- **Careful undo.** Files are checked by content hash, so a file you edited after the run is left alone.
- **Admits doubt.** When the model is unsure, the file goes to `Other/` instead of the wrong folder.
- **Finds duplicates.** Matched by content and moved to `_Duplicates/`, never deleted.
- **Learns from you.** Correct a category and later files follow it.
- **Searches by meaning.** Find "medical reports" without knowing the filename.
- **Private.** Files are read on your machine. Only the optional Smart Rename sends text out.

### Ways to run it

| Interface | Good for | Command |
| :--- | :--- | :--- |
| Command line | Quick runs and scheduled jobs | `smart-organizer ~/Downloads` |
| Desktop app | Reviewing results and editing categories | `smart-organizer-gui` |
| Watch mode | Sorting new files as they arrive | `smart-organizer-watch ~/Downloads` |
| Web app | Trying it out | [Live demo](https://smart-ai-file-organizer.streamlit.app), or `streamlit run streamlit_app.py` from a source checkout |

<details>
<summary>More command-line options</summary>

| Option | What it does |
| :--- | :--- |
| `--recursive` | Include subfolders |
| `--yes` | Skip the confirmation, for scripts and cron jobs |
| `--fast` | Use the quick offline model even if the AI model is installed |
| `--smart-rename` | Suggest descriptive filenames (needs an API key) |
| `--config FILE` | Use your own categories |

</details>

### Optional extras

| Extra | Adds |
| :--- | :--- |
| `smart-ai-file-organizer[ai]` | Transformer model and semantic search |
| `smart-ai-file-organizer[ocr]` | OCR for scans; also needs [Tesseract](https://github.com/tesseract-ocr/tesseract) installed |
| `smart-ai-file-organizer[rename]` | Smart Rename |
| `smart-ai-file-organizer[web]` | Streamlit, for the web app |
| `smart-ai-file-organizer[all]` | Everything above |

Quote the name when installing: `pip install "smart-ai-file-organizer[ai]"`.

## How it works

![Pipeline: scan the folder, move duplicates to _Duplicates/, extract text, classify, then move to a category folder or to Other/ when unsure. Every move is logged so it can be undone.](https://raw.githubusercontent.com/sarawagh27/smart-ai-file-organizer/main/docs/media/how-it-works.png)

The model counts as unsure when its score is low or nearly tied with the runner-up. The safety
model and design are described in [ARCHITECTURE.md](https://github.com/sarawagh27/smart-ai-file-organizer/blob/main/docs/ARCHITECTURE.md).

## Accuracy

Measured on 56 held-out documents in 8 categories. It is a small test set, so treat the numbers as a guide.

| Model | Accuracy |
| :--- | :--- |
| TF-IDF + Naive Bayes (default, offline) | **95%** (53/56) |
| Sentence transformer (`[ai]` extra) | **98%** (55/56) |

Reproduce it with [`scripts/evaluate_classifier.py`](https://github.com/sarawagh27/smart-ai-file-organizer/blob/main/scripts/evaluate_classifier.py). Doubling the training
examples per category from 8 to 16 raised the offline model from 80% to 95%.

## Configuration

To use your own categories, download the
[config template](https://raw.githubusercontent.com/sarawagh27/smart-ai-file-organizer/main/smart_ai_file_organizer/config.example.json) as `my-config.json`. Add the new name to
`categories`, and a few example phrases under the same name in `training_data`. Every category needs both:

```json
{
  "categories": ["Finance", "Recipes", "Other"],
  "training_data": {
    "Finance": ["invoice payment receipt bank account tax"],
    "Recipes": ["ingredients oven bake flour sugar tablespoon"],
    "Other": ["general notes miscellaneous"]
  }
}
```

```bash
smart-organizer ~/Downloads --config my-config.json --dry-run
```

**Smart Rename** turns `scan0023.pdf` into something like `Invoice_Amazon_Mar2024.pdf`. Get a free key from
[NVIDIA Build](https://build.nvidia.com/models), set it as `NVIDIA_API_KEY`, and add `--smart-rename`. It sends the
first 600 characters of each file to NVIDIA.

## Development

```bash
git clone https://github.com/sarawagh27/smart-ai-file-organizer.git
cd smart-ai-file-organizer
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev,web]"

python -m pytest                 # tests, offline
python -m ruff check .           # lint
```

```text
smart_ai_file_organizer/   the package: classifier, extraction, moves, undo, interfaces
tests/                     test suite and the labelled accuracy samples
scripts/                   accuracy benchmark
docs/                      architecture, changelog, roadmap, images
streamlit_app.py           entry point for the hosted demo
```

[Contributing](https://github.com/sarawagh27/smart-ai-file-organizer/blob/main/.github/CONTRIBUTING.md) &middot;
[Changelog](https://github.com/sarawagh27/smart-ai-file-organizer/blob/main/docs/CHANGELOG.md) &middot;
[Roadmap](https://github.com/sarawagh27/smart-ai-file-organizer/blob/main/docs/ROADMAP.md) &middot;
[Security](https://github.com/sarawagh27/smart-ai-file-organizer/blob/main/.github/SECURITY.md)

## License

[MIT](https://github.com/sarawagh27/smart-ai-file-organizer/blob/main/LICENSE) &copy; Sara Wagh
