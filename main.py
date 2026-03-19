import os
import time
from agents.extractor import ExtractorAgent
from agents.checker import CheckerAgent
from agents.quoter import QuoterAgent
from agents.referencer import ReferencerAgent
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch


def save_pdf(query, quoted_results, references, output_folder):
    os.makedirs(output_folder, exist_ok=True)

    # unique filename every time — no permission errors!
    timestamp = int(time.time())
    filename = os.path.join(output_folder, f"research_results_{timestamp}.pdf")

    doc = SimpleDocTemplate(filename, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    # title
    story.append(Paragraph("Research Paper Analyzer", styles['Title']))
    story.append(Spacer(1, 0.2 * inch))

    # query
    story.append(Paragraph(f"Query: {query}", styles['Heading2']))
    story.append(Spacer(1, 0.2 * inch))

    # group quotes by paper
    quotes_by_paper = {}
    for item in quoted_results:
        paper = item["paper"]
        if paper not in quotes_by_paper:
            quotes_by_paper[paper] = []
        quotes_by_paper[paper].append(item["quote"])

    # write quotes section
    story.append(Paragraph("Relevant Quotes Found:", styles['Heading2']))
    story.append(Spacer(1, 0.1 * inch))

    for paper, quotes in quotes_by_paper.items():
        ref_index = references[paper]["index"]

        # paper name as subheading
        story.append(Paragraph(f"From: {paper}", styles['Heading3']))
        story.append(Spacer(1, 0.1 * inch))

        for quote in quotes:
            # quote with reference index
            story.append(Paragraph(f'"{quote}" [{ref_index}]', styles['Normal']))
            story.append(Spacer(1, 0.1 * inch))

    # write references section
    story.append(Spacer(1, 0.3 * inch))
    story.append(Paragraph("References:", styles['Heading2']))
    story.append(Spacer(1, 0.1 * inch))

    for paper, ref_data in references.items():
        for ref in ref_data["ieee_list"]:
            story.append(Paragraph(ref["ieee"], styles['Normal']))
            story.append(Spacer(1, 0.1 * inch))

    doc.build(story)
    print(f"\nI thiiiiinkkkk Weeee areeeee Doneeeee....  \nResults saved to: {filename}")


def run_analyzer():
    print(f"\n{'='*50}")
    print("\n Here starts your RESEARCH PAPER ANALYZER")
    print(f"{'='*50}")

    # get query from user
    query = input("\nEnter your research query please : ")

    papers_folder = "papers"
    output_folder = "output"

    # check papers folder has PDFs
    pdfs = [f for f in os.listdir(papers_folder) if f.endswith(".pdf")]
    if len(pdfs) == 0:
        print("No PDFs found in folder :( ")
        return

    print(f"\nWe have Found {len(pdfs)} PDF(s): {', '.join(pdfs)} in your folder pookie <3  ....")

    # Step 1: Extract and chunk all PDFs
    extractor = ExtractorAgent()
    all_papers = extractor.extract(papers_folder)

    # Step 2: Fix — correctly extract chunks from new structure
    papers_chunks = {}
    for name, data in all_papers.items():
        if isinstance(data, dict):
            papers_chunks[name] = data["chunks"]
        else:
            papers_chunks[name] = data

    # Step 3: Find relevant chunks
    checker = CheckerAgent()
    relevant_chunks = checker.find_relevant_chunks(papers_chunks, query)

    if not relevant_chunks:
        print("\n Aaaaaaa....  No relevant content found for your query!")
        return

    print(f"\n This paper has some relevant info on the topic ;O In couple of minutes you will get what you want :D ")

    # Step 4: Extract exact quotes
    quoter = QuoterAgent()
    quoted_results = quoter.get_all_quotes(relevant_chunks, query)

    if not quoted_results:
        print("\n Ughhhh... No exact quotes could be extracted!")
        return

    # Step 5: Build IEEE references from first page
    referencer = ReferencerAgent()
    references = referencer.build_all_references(quoted_results, all_papers)

    # Step 6: Save PDF
    save_pdf(query, quoted_results, references, output_folder)

    print(f"\n{'='*50}")
    print("Our ANALYSIS is COMPLETE! Thanks for trusting me YOU THE BEAUTY OF THIS UNIVERSE! ")
    print(f"{'='*50}")


if __name__ == "__main__":
    run_analyzer()