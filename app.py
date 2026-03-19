import os
import time
from flask import Flask, request, render_template, send_file, Response, stream_with_context
from werkzeug.utils import secure_filename
from agents.extractor import ExtractorAgent
from agents.checker import CheckerAgent
from agents.quoter import QuoterAgent
from agents.referencer import ReferencerAgent
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "output"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER


def save_pdf(query, quoted_results, references):
    timestamp = int(time.time())
    filename = os.path.join(OUTPUT_FOLDER, f"research_results_{timestamp}.pdf")

    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Research Paper Analyzer", styles['Title']))
    story.append(Spacer(1, 0.2 * inch))
    story.append(Paragraph(f"Query: {query}", styles['Heading2']))
    story.append(Spacer(1, 0.2 * inch))

    quotes_by_paper = {}
    for item in quoted_results:
        paper = item["paper"]
        if paper not in quotes_by_paper:
            quotes_by_paper[paper] = []
        quotes_by_paper[paper].append(item["quote"])

    story.append(Paragraph("Relevant Quotes Found:", styles['Heading2']))
    story.append(Spacer(1, 0.1 * inch))

    for paper, quotes in quotes_by_paper.items():
        ref_index = references[paper]["index"]
        story.append(Paragraph(f"From: {paper}", styles['Heading3']))
        story.append(Spacer(1, 0.1 * inch))
        for quote in quotes:
            story.append(Paragraph(f'"{quote}" [{ref_index}]', styles['Normal']))
            story.append(Spacer(1, 0.1 * inch))

    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph("References:", styles['Heading2']))
    story.append(Spacer(1, 0.1 * inch))

    for paper, ref_data in references.items():
        for ref in ref_data["ieee_list"]:
            story.append(Paragraph(ref["ieee"], styles['Normal']))
            story.append(Spacer(1, 0.1 * inch))

    doc.build(story)
    return filename


@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    query = request.form.get("query", "").strip()
    files = request.files.getlist("papers")

    if not query:
        return render_template("index.html", error="Please enter a query!")
    if not files or files[0].filename == "":
        return render_template("index.html", error="Please upload at least one PDF!")

    # ✅ clear old uploads before saving new ones
    for old_file in os.listdir(UPLOAD_FOLDER):
        old_path = os.path.join(UPLOAD_FOLDER, old_file)
        if os.path.isfile(old_path):
            os.remove(old_path)

    # save new uploaded PDFs
    saved_files = []
    for file in files:
        if file.filename.endswith(".pdf"):
            filename = secure_filename(file.filename)
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)
            saved_files.append(filename)

    if not saved_files:
        return render_template("index.html", error="Only PDF files are accepted!")

    def generate():
        try:
            # Step 1: Extractor
            yield "data: 📄 Step 1/4 — Extractor Agent is reading your PDFs...\n\n"
            extractor = ExtractorAgent()
            all_papers = extractor.extract(UPLOAD_FOLDER)

            papers_chunks = {}
            for name, data in all_papers.items():
                if isinstance(data, dict):
                    papers_chunks[name] = data["chunks"]
                else:
                    papers_chunks[name] = data

            total_chunks = sum(len(c) for c in papers_chunks.values())
            yield f"data: ✅ Extraction done! {len(all_papers)} paper(s), {total_chunks} chunks ready.\n\n"

            # Step 2: Checker
            yield "data: 🔍 Step 2/4 — Checker Agent is finding relevant chunks...\n\n"
            checker = CheckerAgent()
            relevant_chunks = checker.find_relevant_chunks(papers_chunks, query)

            if not relevant_chunks:
                yield "data: ❌ No relevant content found for your query!\n\n"
                yield "data: DONE:error\n\n"
                return

            yield f"data: ✅ Checker done! {len(relevant_chunks)} relevant chunk(s) found.\n\n"

            # Step 3: Quoter
            yield "data: ✍️ Step 3/4 — Quoter Agent is extracting exact quotes...\n\n"
            quoter = QuoterAgent()
            quoted_results = quoter.get_all_quotes(relevant_chunks, query)

            if not quoted_results:
                yield "data: ❌ No exact quotes could be extracted!\n\n"
                yield "data: DONE:error\n\n"
                return

            yield f"data: ✅ Quoter done! {len(quoted_results)} quote(s) extracted.\n\n"

            # Step 4: Referencer
            yield "data: 📚 Step 4/4 — Referencer Agent is building IEEE references...\n\n"
            referencer = ReferencerAgent()
            references = referencer.build_all_references(quoted_results, all_papers)
            yield "data: ✅ References built!\n\n"

            # Save PDF
            yield "data: 💾 Saving your results as PDF...\n\n"
            output_file = save_pdf(query, quoted_results, references)
            yield f"data: DONE:{output_file}\n\n"

        except Exception as e:
            yield f"data: ❌ Something went wrong: {str(e)}\n\n"
            yield "data: DONE:error\n\n"

    return Response(stream_with_context(generate()), mimetype="text/event-stream")


@app.route("/download")
def download():
    filepath = request.args.get("file")
    if filepath and os.path.exists(filepath):
        return send_file(filepath, as_attachment=True,
                        download_name="research_results.pdf")
    return "File not found!", 404


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)