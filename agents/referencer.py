from agents import Agent

class ReferencerAgent(Agent):
    def __init__(self):
        super().__init__(
            name="Referencer",
            role="""You are an expert in IEEE citation formatting.
            You will be given the first page text of a research paper.
            Your job is to extract the paper's own details and format
            them as a proper IEEE reference.

            Extract these fields:
            - AUTHORS: all author names listed on the paper
            - TITLE: the title of the paper
            - JOURNAL: the journal or conference name
            - VOLUME: volume and issue number if available
            - YEAR: publication year

            Then format as IEEE:
            [N] F. Lastname, F. Lastname, "Title," Journal, vol. X,
                no. Y, pp. XX-XX, Year.

            Reply in this EXACT format:
            AUTHORS: [extracted authors]
            TITLE: [extracted title]
            JOURNAL: [extracted journal name]
            VOLUME: [vol and issue]
            YEAR: [year]
            IEEE: [full IEEE formatted reference]"""
        )

    def build_reference(self, first_page_text, index):
        task = f"""Extract the paper details and build an IEEE reference
from this first page of a research paper:

{first_page_text}"""

        response = self.think(task)

        ref = {"index": index}

        if response is None:
            ref["ieee"] = f"[{index}] Reference could not be extracted."
            return ref

        for line in response.split("\n"):
            line = line.strip()
            if line.startswith("AUTHORS:"):
                ref["authors"] = line.replace("AUTHORS:", "").strip()
            elif line.startswith("TITLE:"):
                ref["title"] = line.replace("TITLE:", "").strip()
            elif line.startswith("JOURNAL:"):
                ref["journal"] = line.replace("JOURNAL:", "").strip()
            elif line.startswith("VOLUME:"):
                ref["volume"] = line.replace("VOLUME:", "").strip()
            elif line.startswith("YEAR:"):
                ref["year"] = line.replace("YEAR:", "").strip()
            elif line.startswith("IEEE:"):
                ref["ieee"] = line.replace("IEEE:", "").strip()

        if "ieee" not in ref:
            ref["ieee"] = f"[{index}] Reference could not be formatted."

        return ref

    def build_all_references(self, quoted_results, all_papers):
        unique_papers = list(set(item["paper"] for item in quoted_results))
        references = {}

        print(f"\nlalallalallaaaa.... Building IEEE references for {len(unique_papers)} paper(s)...")

        for i, paper_name in enumerate(unique_papers, start=1):
            paper_data = all_papers.get(paper_name, {})

            # get only the FIRST PAGE text
            chunks = paper_data.get("chunks", [])
            first_page_text = chunks[0] if chunks else ""

            print(f"\n Reading first page of: {paper_name}")
            ref = self.build_reference(first_page_text, i)

            references[paper_name] = {
                "index": i,
                "paper": paper_name,
                "ieee_list": [ref]
            }

            print(f"   IEEE reference built!")
            print(f"   → {ref.get('ieee', 'N/A')}")

        return references
